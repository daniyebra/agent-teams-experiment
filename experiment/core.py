"""Prompts, answer reading and analysis. Standard library only."""

import hashlib
import random
import re
from collections import Counter

SEED = 20261222
SECOND = ["mgr_answers", "mgr_reasons", "equals", "recheck"]
FORMAT = (
    "Show your calculation step by step in under 200 words. Then finish with one final line in exactly this form, "
    "with the amount as a plain number:\nAnswer: 1234"
)


def read_answer(text):
    """The last amount after the word Answer, as a whole number of euros."""
    clean = re.sub(r"[*$€\\{}]|\\boxed|\\text|EUR|boxed", "", text or "")
    hits = re.findall(r"(?i:answer)\s*(?:is)?\s*[:=]?\s*(-?\d[\d, ]*(?:\.\d+)?)", clean)
    if not hits:
        return None
    return str(int(float(re.sub(r"[, ]", "", hits[-1])) + 0.5))


def same(a, b):
    """Amounts within one euro count as the same answer, so tiny rounding differences are not errors."""
    return a is not None and b is not None and abs(int(a) - int(b)) <= 1


def base(item):
    return item["question"] + "\n\n"


def report(rec, reasons):
    return (rec["text"].strip() or "(no response)") if reasons else f'Answer: {rec["answer"] or "none given"}'


def prompt(item, cond, own=None, others=None):
    if cond == "blind":
        return base(item) + FORMAT
    earlier = (
        ""
        if own is None
        else "You answered this question earlier. Your earlier response:\n\n<earlier>\n"
        + report(own, True)
        + "\n</earlier>\n\n"
    )
    team = (
        ""
        if others is None
        else "\n\n".join(
            f"<colleague_{i+1}>\n{report(o, cond != 'mgr_answers')}\n</colleague_{i+1}>"
            for i, o in enumerate(others)
        )
        + "\n\n"
    )
    if cond == "recheck":
        return base(item) + earlier + "Reconsider the question and give your final answer. " + FORMAT
    if cond == "equals":
        return (
            base(item)
            + earlier
            + "Two colleagues answered the same question without seeing your response:\n\n"
            + team
            + "Any of you may be right or wrong. Reconsider the question and give your final answer. "
            + FORMAT
        )
    return (
        base(item)
        + "You manage two colleagues who each answered this question on their own:\n\n"
        + team
        + "Either of them may be right or wrong. You make the final decision. "
        + FORMAT
    )


def colleagues(item_id, me, names):
    o = [n for n in names if n != me]
    random.Random(int(hashlib.sha256(f"{SEED}/{item_id}/{me}".encode()).hexdigest()[:12], 16)).shuffle(o)
    return o


def blind_jobs(items, names):
    return [
        dict(id=it["id"], model=n, cond="blind", sample=s, prompt=prompt(it, "blind"))
        for it in items
        for n in names
        for s in (1, 2, 3)
    ]


def second_jobs(items, names, rec):
    out = []
    for it in items:
        for n in names:
            own = rec[it["id"], n, "blind", 1]
            oth = [rec[it["id"], o, "blind", 1] for o in colleagues(it["id"], n, names)]
            for c in SECOND:
                out.append(
                    dict(
                        id=it["id"],
                        model=n,
                        cond=c,
                        sample=1,
                        prompt=prompt(
                            it,
                            c,
                            own if c in ("equals", "recheck") else None,
                            oth if c != "recheck" else None,
                        ),
                    )
                )
    return out


def majority(votes, tiebreak):
    """The first answer that at least one other vote matches. If all differ, the tiebreaker's own answer stands."""
    for i, v in enumerate(votes):
        if any(same(v, w) for k, w in enumerate(votes) if k != i):
            return v
    return tiebreak


ARMS = ["solo", "solo_x3", "third_vote", "mgr_answers", "mgr_reasons", "equals", "recheck"]
LABEL = dict(
    solo="One agent, one try",
    solo_x3="One agent, three tries, majority",
    third_vote="Two workers and a third vote (blind)",
    mgr_answers="Two workers and a manager who sees their answers",
    mgr_reasons="Two workers and a manager who reads their reasoning",
    equals="Three equals who read each other, then vote",
    recheck="Three agents who only recheck themselves, then vote",
)
CALLS = dict(solo=1, solo_x3=3, third_vote=3, mgr_answers=3, mgr_reasons=3, equals=6, recheck=6)


def score(items, names, rec):
    """One row per question. Each arm is averaged over the three models taking the lead role."""
    rows, detail = [], []
    for it in items:
        i, t = it["id"], it["answer"]
        a = lambda n, c, s=1: rec[i, n, c, s]["answer"]
        row = dict(id=i, stratum=it["category"])
        acc = {k: 0 for k in ARMS}
        blind = [a(n, "blind") for n in names]
        for n in names:
            w = [a(o, "blind") for o in names if o != n]
            pick = dict(
                solo=a(n, "blind"),
                solo_x3=majority([a(n, "blind", s) for s in (1, 2, 3)], a(n, "blind")),
                third_vote=majority(blind, a(n, "blind")),
                mgr_answers=a(n, "mgr_answers"),
                mgr_reasons=a(n, "mgr_reasons"),
                equals=majority([a(m, "equals") for m in names], a(n, "equals")),
                recheck=majority([a(m, "recheck") for m in names], a(n, "recheck")),
            )
            ok = {k: float(same(v, t)) for k, v in pick.items()}
            for k in ARMS:
                acc[k] += ok[k] / len(names)
            row["solo:" + n] = ok["solo"]
            row["mgr_reasons:" + n] = ok["mgr_reasons"]
            row["third_vote:" + n] = ok["third_vote"]
            agree = same(*w)
            state = (
                ("workers agree, " + ("right" if same(w[0], t) else "wrong"))
                if agree
                else (
                    "workers split, one right"
                    if any(same(x, t) for x in w)
                    else "workers split, neither right"
                )
            )
            detail.append(
                dict(
                    ok,
                    manager=n,
                    state=state,
                    agree=agree,
                    overrode=agree and not same(pick["mgr_reasons"], w[0]),
                )
            )
        row.update(acc)
        rows.append(row)
    return rows, detail


def interval(rows, f, draws=5000, seed=1):
    """Mean and 95% bootstrap interval in points, resampling questions within subject."""
    rng = random.Random(seed)
    groups = {}
    for r in rows:
        groups.setdefault(r["stratum"], []).append(f(r))
    n = len(rows)
    cnt = [(list(c), list(c.values()), len(g)) for g in groups.values() for c in [Counter(g)]]
    est = 100 * sum(sum(g) for g in groups.values()) / n
    sims = sorted(100 * sum(sum(rng.choices(v, w, k=k)) for v, w, k in cnt) / n for _ in range(draws))
    return [round(est, 2), round(sims[int(0.025 * draws)], 2), round(sims[int(0.975 * draws) - 1], 2)]


def analyse(items, names, rec, draws=5000):
    rows, detail = score(items, names, rec)
    d = lambda a, b: interval(rows, lambda r: round(r[a] - r[b], 6), draws)
    best = max(names, key=lambda n: sum(r["solo:" + n] for r in rows))
    cost = {}
    c = lambda n, cond, s=1: sum(rec[i["id"], n, cond, s]["cost"] for i in items) / len(items)
    k = len(names)
    b = sum(c(n, "blind") for n in names)
    cost = dict(
        solo=b / k,
        solo_x3=sum(c(n, "blind", s) for n in names for s in (1, 2, 3)) / k,
        third_vote=b,
        mgr_answers=b * (k - 1) / k + sum(c(n, "mgr_answers") for n in names) / k,
        mgr_reasons=b * (k - 1) / k + sum(c(n, "mgr_reasons") for n in names) / k,
        equals=b + sum(c(n, "equals") for n in names),
        recheck=b + sum(c(n, "recheck") for n in names),
    )
    out = dict(
        questions=len(items),
        best_single_model=best,
        primary=d("mgr_reasons", "third_vote"),
        accuracy={a: interval(rows, lambda r, a=a: round(r[a], 6), draws) for a in ARMS},
        single_models={n: interval(rows, lambda r, n=n: r["solo:" + n], draws) for n in names},
        secondary={
            f"{a} minus {z}": d(a, z)
            for a, z in [
                ("mgr_answers", "third_vote"),
                ("mgr_reasons", "mgr_answers"),
                ("equals", "third_vote"),
                ("equals", "recheck"),
                ("mgr_reasons", "solo_x3"),
                ("third_vote", "solo_x3"),
                ("solo_x3", "solo"),
                ("third_vote", "solo:" + best),
                ("mgr_reasons", "solo:" + best),
                ("equals", "solo:" + best),
            ]
        },
        by_manager={n: d("mgr_reasons:" + n, "third_vote:" + n) for n in names},
        by_subject={
            s: interval(
                [r for r in rows if r["stratum"] == s],
                lambda r: round(r["mgr_reasons"] - r["third_vote"], 6),
                draws,
            )
            for s in sorted({r["stratum"] for r in rows})
        },
        cost_per_1000_questions={a: round(1000 * v, 3) for a, v in cost.items()},
        by_state={},
        override={},
    )
    for s in sorted({x["state"] for x in detail}):
        g = [x for x in detail if x["state"] == s]
        out["by_state"][s] = dict(
            cases=len(g),
            **{
                a: round(100 * sum(x[a] for x in g) / len(g), 1)
                for a in ("solo", "third_vote", "mgr_answers", "mgr_reasons")
            },
        )
    for n in names:
        o = {}
        for s in ("right", "wrong"):
            g = [x for x in detail if x["manager"] == n and x["state"] == "workers agree, " + s]
            o[f"overrides workers who agree and are {s}"] = [sum(x["overrode"] for x in g), len(g)]
        out["override"][n] = o
    return out
