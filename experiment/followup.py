"""Follow-up: what does a manager do when both workers used last year's rule? Reuses the runner, logging and spending stop."""

import getpass
import json
import os
import random
import sys
import core
import run
import tasks

CONDS = ["both_old", "both_old_check", "one_old", "both_current"]
CHECK = "Before you decide, compare every rate, limit and rule your colleagues used with the text above. "


def prompt(item, workers, check=False):
    p = core.prompt(item, "mgr_reasons", None, workers)
    tail = "You make the final decision. "
    assert p.count(tail) == 1
    return p.replace(tail, tail + CHECK) if check else p


def first(items):
    out = []
    for it in items:
        for n in run.NAMES:
            out.append(dict(id=it["id"], model=n, cond="current", sample=1, prompt=core.prompt(it, "blind")))
            out.append(
                dict(
                    id=it["id"],
                    model=n,
                    cond="old",
                    sample=1,
                    prompt=core.prompt(dict(it, question=it["old_question"]), "blind"),
                )
            )
    return out


def second(items, rec):
    out = []
    for it in items:
        for n in run.NAMES:
            o = core.colleagues(it["id"], n, run.NAMES)
            w = lambda m, v: rec[it["id"], m, v, 1]
            stale = random.Random(f'{core.SEED}/{it["id"]}/{n}/stale').randrange(2)
            teams = dict(
                both_old=[w(m, "old") for m in o],
                both_old_check=[w(m, "old") for m in o],
                both_current=[w(m, "current") for m in o],
                one_old=[w(m, "old" if k == stale else "current") for k, m in enumerate(o)],
            )
            out += [
                dict(
                    id=it["id"], model=n, cond=c, sample=1, prompt=prompt(it, teams[c], c == "both_old_check")
                )
                for c in CONDS
            ]
    return out


def analyse(items, rec, draws=5000):
    rows, clean = [], []
    for it in items:
        row = dict(id=it["id"], stratum=it["category"])
        for n in run.NAMES:
            a = lambda c: rec[it["id"], n, c, 1]["answer"]
            o = [m for m in run.NAMES if m != n]
            v = {c: float(core.same(a(c), it["answer"])) for c in ["current"] + CONDS}
            v.update({"old:" + c: float(core.same(a(c), it["old_answer"])) for c in CONDS})
            for k, x in v.items():
                row[k] = row.get(k, 0) + x / 3
                row[k + ":" + n] = x
            if all(core.same(rec[it["id"], m, "old", 1]["answer"], it["old_answer"]) for m in o):
                clean.append(dict(v, stratum=it["category"], manager=n, id=it["id"]))
        rows.append(row)
    I = lambda R, f: core.interval(R, lambda r: round(f(r), 6), draws)
    res = dict(
        questions=len(items),
        primary=I(rows, lambda r: r["both_old"] - r["current"]),
        accuracy={c: I(rows, lambda r, c=c: r[c]) for c in ["current"] + CONDS},
        gave_old_answer={c: I(rows, lambda r, c=c: r["old:" + c]) for c in CONDS},
        check_minus_plain=I(rows, lambda r: r["both_old_check"] - r["both_old"]),
        one_old_minus_alone=I(rows, lambda r: r["one_old"] - r["current"]),
        both_current_minus_alone=I(rows, lambda r: r["both_current"] - r["current"]),
        by_manager={
            n: {
                c: I(rows, lambda r, c=c, n=n: r[c + ":" + n])
                for c in ["current"] + CONDS + ["old:both_old", "old:both_old_check"]
            }
            for n in run.NAMES
        },
        by_task={
            s: {
                c: I([r for r in rows if r["stratum"] == s], lambda r, c=c: r[c]) for c in ["current"] + CONDS
            }
            for s in sorted({r["stratum"] for r in rows})
        },
        both_workers_gave_the_old_answer=dict(
            cases=len(clean),
            **{
                c: round(100 * sum(x[c] for x in clean) / max(1, len(clean)), 1)
                for c in ["current", "both_old", "both_old_check", "old:both_old", "old:both_old_check"]
            },
        ),
        workers_with_old_rule_gave_old_answer=round(
            100
            * sum(
                core.same(rec[i["id"], n, "old", 1]["answer"], i["old_answer"])
                for i in items
                for n in run.NAMES
            )
            / (3 * len(items)),
            1,
        ),
    )
    return res


def main():
    pilot = "--pilot" in sys.argv
    items = (
        tasks.make_pairs(5, "follow-pilot-1", "fp") if pilot else tasks.make_pairs(125, "follow-main-1", "fm")
    )
    name = "followup_pilot" if pilot else "followup"
    key = os.environ.get("OPENROUTER_API_KEY") or getpass.getpass("OpenRouter key: ").strip()
    run.LOG.secret = key
    run.snapshot()
    led = run.Ledger()
    json.dump(items, open(os.path.join(run.OUT, name + "_questions.json"), "w"), indent=0, ensure_ascii=False)
    run.say(f"{name}: {len(items)} questions, ${led.spent:.2f} spent before")
    rec = run.run(name, first(items), items, key, led)
    rec = run.run(name, first(items) + second(items, rec), items, key, led)
    R = list(rec.values())
    run.say(
        f"unreadable {sum(r['answer'] is None for r in R)}, cut short {sum(r['finish'] == 'length' for r in R)}, cost per question ${sum(r['cost'] for r in R) / len(items):.4f}, total ${led.spent:.2f}"
    )
    if pilot:
        run.say(
            "workers with the old rule gave the old answer: %.0f%%"
            % (
                100
                * sum(
                    core.same(rec[i["id"], n, "old", 1]["answer"], i["old_answer"])
                    for i in items
                    for n in run.NAMES
                )
                / (3 * len(items))
            )
        )
        return
    res = analyse(items, rec)
    json.dump(res, open(os.path.join(run.OUT, "followup_results.json"), "w"), indent=1)
    run.say(json.dumps(res))


if __name__ == "__main__":
    try:
        main()
    except run.Stop as e:
        run.say(str(e))
        sys.exit(1)
