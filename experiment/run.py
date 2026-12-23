"""Runs the verification, asks before the full experiment, then writes REPORT.md. Safe to stop and start again."""

import datetime
import getpass
import hashlib
import http.client
import json
import os
import platform
import shutil
import ssl
import sys
import threading
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor, FIRST_COMPLETED, wait
import core

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
P = lambda *a: os.path.join(HERE, *a)
QUESTIONS = os.path.join(ROOT, "data", "questions.json")
CFG = json.load(open(P("config.json")))
NAMES = list(CFG["models"])
BASE = os.environ.get("AGENTCMP_BASE_URL", CFG["base_url"])
OUT = os.environ.get("AGENTCMP_OUT", os.path.join(ROOT, "results", "new"))
os.makedirs(OUT, exist_ok=True)
CAP = float(os.environ.get("AGENTCMP_BUDGET", CFG["budget_usd"]))
PAUSE = float(os.environ.get("AGENTCMP_PAUSE", 2))

SOFT = float(os.environ.get("AGENTCMP_STOP_AFTER", "inf"))
START = time.time()


class Stop(Exception):
    pass


now = lambda: datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="milliseconds")


class Log:
    """Everything sent and received, one line per attempt. Request headers, which carry the key, are never written."""

    def __init__(self):
        self.lock = threading.Lock()
        self.secret = None

    def write(self, name, obj):
        line = json.dumps(obj, ensure_ascii=False)
        if self.secret:
            line = line.replace(self.secret, "[key removed]")
        with self.lock, open(os.path.join(OUT, name), "a", encoding="utf-8") as f:
            f.write(line + "\n")


LOG = Log()


def say(*a, **k):
    print(*a, **k)
    t = " ".join(map(str, a)).strip()
    if t:
        LOG.write("run_log.jsonl", dict(at=now(), text=t))


def snapshot():
    """Records the code, settings, machine and the public model listings at the start of each launch."""
    d = os.path.join(OUT, "snapshots", now().replace(":", "-"))
    os.makedirs(d)
    h = {}
    files = [P(n) for n in ("run.py", "core.py", "tasks.py", "followup.py", "config.json")]
    for path in files + [QUESTIONS, os.path.join(ROOT, "docs", "protocol.md")]:
        n = os.path.basename(path)
        shutil.copyfile(path, os.path.join(d, n))
        h[n] = hashlib.sha256(open(path, "rb").read()).hexdigest()
    listing = {}
    for n, m in CFG["models"].items():
        try:
            listing[n] = api("/models/" + m["id"] + "/endpoints", None, timeout=30)[0]
        except Exception as e:
            listing[n] = "not available: " + str(e)
    json.dump(
        dict(
            at=now(),
            python=sys.version,
            system=platform.platform(),
            base_url=BASE,
            budget_usd=CAP,
            sha256=h,
            model_listings=listing,
        ),
        open(os.path.join(d, "manifest.json"), "w"),
        indent=1,
    )


def tls():
    c = ssl.create_default_context()
    if not c.cert_store_stats()["x509_ca"] and os.path.exists("/etc/ssl/cert.pem"):
        c.load_verify_locations("/etc/ssl/cert.pem")
    return c


TLS = tls()


def api(path, key, body=None, timeout=180):
    h = {"Content-Type": "application/json"}
    if key:
        h["Authorization"] = "Bearer " + key
    r = urllib.request.Request(BASE + path, data=json.dumps(body).encode() if body else None, headers=h)
    with urllib.request.urlopen(r, timeout=timeout, context=TLS if BASE.startswith("https") else None) as f:
        return json.load(f), {k: v for k, v in f.headers.items() if k.lower() != "set-cookie"}


class Ledger:
    """Counts every dollar, across restarts. A call only starts if its worst case still fits under the cap."""

    def __init__(self):
        self.path = os.path.join(OUT, "spend.jsonl")
        self.lock = threading.Lock()
        self.held = 0.0
        self.spent = sum(json.loads(l)["usd"] for l in open(self.path)) if os.path.exists(self.path) else 0.0

    def hold(self, usd):
        with self.lock:
            if self.spent + self.held + usd > CAP:
                raise Stop(f"Budget stop: ${self.spent:.2f} spent, limit ${CAP:.2f}. Nothing more was sent.")
            self.held += usd

    def settle(self, held, usd, why):
        with self.lock:
            self.held -= held
            if usd:
                self.spent += usd
                with open(self.path, "a") as f:
                    f.write(json.dumps(dict(usd=usd, why=why)) + "\n")


def worst(m, prompt):
    return len(prompt.encode()) / 2 / 1e6 * m["in_per_m"] + CFG["max_tokens"] / 1e6 * m["out_per_m"]


def call(job, key, ledger, halt):
    m = CFG["models"][job["model"]]
    body = dict(
        model=m["id"],
        messages=[dict(role="user", content=job["prompt"])],
        max_tokens=CFG["max_tokens"],
        reasoning=dict(effort="none"),
        provider=dict(only=[m["provider"]], allow_fallbacks=False),
    )
    for attempt in range(6):
        if halt.is_set():
            return None
        h = worst(m, job["prompt"])
        ledger.hold(h)
        usd, why = 0.0, "ok"
        entry = dict(
            sent_at=now(),
            id=job["id"],
            model=job["model"],
            cond=job["cond"],
            sample=job["sample"],
            attempt=attempt + 1,
            request=body,
        )
        try:
            t = time.time()
            r, entry["response_headers"] = api("/chat/completions", key, body)
            entry["response"] = r
            if r.get("error"):
                raise urllib.error.HTTPError(
                    "", int(r["error"].get("code") or 500), str(r["error"].get("message")), {}, None
                )
            u = r.get("usage") or {}
            usd = u.get("cost")
            if usd is None:
                usd, why = h, "cost missing, worst case assumed"
            ch = r["choices"][0]
            text = ch["message"].get("content") or ""
            if ch.get("finish_reason") == "error":
                raise ValueError("provider error")
            return dict(
                id=job["id"],
                model=job["model"],
                cond=job["cond"],
                sample=job["sample"],
                answer=core.read_answer(text),
                text=text,
                finish=ch.get("finish_reason"),
                served=r.get("model"),
                provider=r.get("provider"),
                cost=usd,
                seconds=round(time.time() - t, 2),
                tokens_in=u.get("prompt_tokens"),
                tokens_out=u.get("completion_tokens"),
                tokens_hidden=(u.get("completion_tokens_details") or {}).get("reasoning_tokens") or 0,
            )
        except urllib.error.HTTPError as e:
            try:
                detail = e.read().decode(errors="replace")
            except Exception:
                detail = str(e.reason)
            entry["error"] = f"HTTP {e.code}: {detail}"
            if e.code == 401:
                raise Stop("OpenRouter rejected the key (401). Check it and run again.")
            if e.code == 402:
                raise Stop(
                    "OpenRouter says there is not enough credit (402). Add credit and run again. Finished answers are saved."
                )
            if e.code in (400, 403, 404):
                raise Stop(f'{m["id"]} refused the request ({e.code}): {detail[:400]}')
            last = f"HTTP {e.code}"
        except (OSError, http.client.HTTPException, ValueError, KeyError, IndexError, TypeError) as e:
            last = entry["error"] = f"{type(e).__name__}: {e}"
            if (
                isinstance(e, (OSError, http.client.HTTPException))
                and not isinstance(e, urllib.error.URLError)
                and not usd
            ):
                usd, why = h, "no reply, worst case assumed"
        finally:
            ledger.settle(h, usd, why)
            LOG.write("calls_full.jsonl", dict(entry, received_at=now(), cost_usd=usd, cost_note=why))
        time.sleep(min(60, PAUSE * 2**attempt))
    say(f'\n  gave up for now on {job["id"]}/{job["model"]}/{job["cond"]}: {last}')
    return None


def load(name):
    p, rec = os.path.join(OUT, name + ".jsonl"), {}
    if os.path.exists(p):
        for l in open(p):
            try:
                r = json.loads(l)
            except ValueError:
                continue  # a line cut short when the run was stopped
            rec[r["id"], r["model"], r["cond"], r["sample"]] = r
    return rec


def run(name, jobs, items, key, ledger):
    rec = load(name)
    todo = [j for j in jobs if (j["id"], j["model"], j["cond"], j["sample"]) not in rec]
    if not todo:
        return rec
    halt = threading.Event()
    t0 = time.time()
    done = 0
    stop = None
    p = os.path.join(OUT, name + ".jsonl")
    if os.path.exists(p) and os.path.getsize(p) and open(p, "rb").read()[-1:] != b"\n":
        open(p, "a").write("\n")
    with ThreadPoolExecutor(CFG["workers"]) as ex, open(p, "a") as f:
        it = iter(todo)
        live = set()
        try:
            while True:
                if time.time() - START > SOFT and not stop:
                    stop = Stop(
                        "Pausing at the time limit. Finished answers are saved; run again to continue."
                    )
                while len(live) < CFG["workers"] * 2 and not halt.is_set() and not stop:
                    j = next(it, None)
                    if j is None:
                        break
                    live.add(ex.submit(call, j, key, ledger, halt))
                if not live:
                    break
                fin, live = wait(live, return_when=FIRST_COMPLETED)
                for x in fin:
                    try:
                        r = x.result()
                    except Stop as e:
                        stop = stop or e
                        halt.set()
                        continue
                    if r:
                        rec[r["id"], r["model"], r["cond"], r["sample"]] = r
                        f.write(json.dumps(r) + "\n")
                        f.flush()
                    done += 1
                    if done % 20 == 0 or done == len(todo):
                        left = (time.time() - t0) / done * (len(todo) - done) / 60
                        print(
                            f"\r  {done}/{len(todo)} answers, ${ledger.spent:.2f} spent in total, about {left:.0f} min left in this stage   ",
                            end="",
                            flush=True,
                        )
        except KeyboardInterrupt:
            halt.set()
            print("\nStopping. Finished answers are saved; run again to continue.")
            raise
    print()
    if stop:
        raise stop
    missing = [j for j in jobs if (j["id"], j["model"], j["cond"], j["sample"]) not in rec]
    if missing:
        raise Stop(
            f"{len(missing)} answers did not arrive after several tries. Run again to fetch just those."
        )
    return rec


def stage(name, items, key, ledger):
    say("  First answers")
    rec = run(name, core.blind_jobs(items, NAMES), items, key, ledger)
    say("  Managers, equals and rechecks")
    return run(name, core.blind_jobs(items, NAMES) + core.second_jobs(items, NAMES, rec), items, key, ledger)


def verify(rec, items, n_main, ledger):
    """Checks plumbing, cost and whether agents disagree enough. Shows no comparison between teams."""
    R = list(rec.values())
    n = len(items)
    checks = []
    for m in NAMES:
        g = [r for r in R if r["model"] == m]
        bad = sum(r["answer"] is None for r in g) / len(g)
        cut = sum(r["finish"] == "length" for r in g) / len(g)
        hid = sum((r["tokens_hidden"] or 0) > 0 for r in g) / len(g)
        served = {r["served"] for r in g}
        checks += [
            (f"{m}: answers readable ({1 - bad:.0%}, need 97%)", bad <= 0.03),
            (f"{m}: cut short ({cut:.1%}, allow 2%)", cut <= 0.02),
            (f"{m}: hidden reasoning off ({hid:.0%} of replies used it, allow 2%)", hid <= 0.02),
            (f"{m}: one model version served {sorted(map(str, served))}", len(served) == 1),
        ]
    first = [[rec[i["id"], m, "blind", 1]["answer"] for m in NAMES] for i in items]
    split = sum(not (core.same(a[0], a[1]) and core.same(a[1], a[2])) for a in first) / n
    right = sum(core.same(x, i["answer"]) for a, i in zip(first, items) for x in a) / (n * len(NAMES))
    each = sum(r["cost"] for r in R) / n
    total = ledger.spent + each * n_main * 1.15
    checks += [
        (f"agents disagree on some questions ({split:.0%}, need 25%)", split >= 0.25),
        (f"questions neither trivial nor hopeless ({right:.0%} right, need 40 to 85%)", 0.4 <= right <= 0.85),
        (f"projected total ${total:.2f} including 15% margin (limit ${CAP:.2f})", total <= CAP),
    ]
    say("\nVerification")
    [say(("  PASS  " if ok else "  FAIL  ") + t) for t, ok in checks]
    return all(ok for _, ok in checks), total


def write_report(res, ledger):
    f = lambda v: f"{v[0]:+.1f} points (95% interval {v[1]:+.1f} to {v[2]:+.1f})"
    p = res["primary"]
    verdict = (
        "The manager who reads the work beat the blind third vote."
        if p[1] > 0
        else (
            "The blind third vote beat the manager who reads the work."
            if p[2] < 0
            else "This run could not tell the manager and the third vote apart."
        )
    )
    L = [
        "# Does a manager add anything over a third vote?",
        "",
        f"**{verdict}** Manager minus third vote: {f(p)}. {res['questions']} questions. Total spend ${ledger.spent:.2f}.",
        "",
        "| Team | Calls | Accuracy | 95% interval | Cost per 1,000 questions |",
        "|---|---:|---:|---:|---:|",
    ]
    L += [
        f"| {core.LABEL[a]} | {core.CALLS[a]} | {v[0]:.1f}% | {v[1]:.1f} to {v[2]:.1f} | ${res['cost_per_1000_questions'][a]:.2f} |"
        for a, v in res["accuracy"].items()
    ]
    L += ["", "## Each model alone", ""] + [
        f"- {n}: {v[0]:.1f}% ({v[1]:.1f} to {v[2]:.1f})" for n, v in res["single_models"].items()
    ]
    L += ["", "## Secondary comparisons (descriptive, not corrected for multiple looks)", ""] + [
        f"- {k.replace('_', ' ')}: {f(v)}" for k, v in res["secondary"].items()
    ]
    L += ["", "## Manager minus third vote, by who manages and by subject", ""] + [
        f"- {k}: {f(v)}" for k, v in {**res["by_manager"], **res["by_subject"]}.items()
    ]
    L += [
        "",
        "## Where the difference comes from",
        "",
        "| Workers | Cases | Manager alone, blind | Third vote | Manager sees answers | Manager reads reasoning |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    L += [
        f"| {s} | {v['cases']} | {v['solo']}% | {v['third_vote']}% | {v['mgr_answers']}% | {v['mgr_reasons']}% |"
        for s, v in res["by_state"].items()
    ]
    L += ["", "## How often each manager overrules two workers who agree", ""] + [
        f"- {n}: " + "; ".join(f"{k} {a}/{b}" for k, (a, b) in o.items()) for n, o in res["override"].items()
    ]
    open(os.path.join(OUT, "REPORT.md"), "w").write("\n".join(L) + "\n")
    json.dump(res, open(os.path.join(OUT, "results.json"), "w"), indent=1)


def main():
    data = json.load(open(QUESTIONS))
    ledger = Ledger()
    key = (
        os.environ.get("OPENROUTER_API_KEY")
        or getpass.getpass("Paste your OpenRouter key (it stays hidden and is not saved): ").strip()
    )
    if not key:
        raise Stop("No key given.")
    LOG.secret = key if len(key) > 12 else None
    snapshot()
    try:
        info = api("/key", key, timeout=30)[0]["data"]
    except urllib.error.HTTPError as e:
        raise Stop(
            "OpenRouter rejected the key. Check it and run again."
            if e.code in (401, 403)
            else f"OpenRouter answered {e.code}. Try again in a few minutes."
        )
    except OSError as e:
        raise Stop(f"Could not reach OpenRouter ({e}). Check your internet connection and run again.")
    lim = info.get("limit")
    say(
        f"Key works. Limit on the key: {'none set' if lim is None else f'${lim:.2f}'}. This program's own limit: ${CAP:.2f}. Spent so far: ${ledger.spent:.2f}."
    )
    say(f"\nVerification run, {len(data['verification'])} questions kept apart from the real ones")
    ok, total = verify(
        stage("verification", data["verification"], key, ledger),
        data["verification"],
        len(data["main"]),
        ledger,
    )
    if not ok:
        raise Stop("Verification failed, so the full run did not start. Check the lines above.")
    if not load("main") and input(
        f"\nAll checks passed. Full run: {len(data['main'])} questions, about ${total:.2f} in total. Type yes to start: "
    ).strip().lower() not in ("yes", "y"):
        raise Stop("Full run not started. Run again when ready; the verification will not be repeated.")
    say(f"\nFull run, {len(data['main'])} questions")
    rec = stage("main", data["main"], key, ledger)
    say("  Analysing")
    write_report(core.analyse(data["main"], NAMES, rec), ledger)
    print("\nDone. Open " + os.path.join(OUT, "REPORT.md"))


if __name__ == "__main__":
    try:
        main()
    except Stop as e:
        say("\n" + str(e))
        sys.exit(1)
    except KeyboardInterrupt:
        sys.exit(130)
