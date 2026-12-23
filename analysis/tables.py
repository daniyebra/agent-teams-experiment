"""Rebuilds the extra tables in docs/extra-tables.md from the logs. No model calls.

Usage: python3 analysis/tables.py [results folder] > docs/extra-tables.md
"""

import collections
import datetime
import gzip
import json
import os
import sys

H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(H, "experiment"))
import core

RES = sys.argv[1] if len(sys.argv) > 1 else os.path.join(H, "results", "2026-12-22")


def lines(n):
    p = os.path.join(RES, n)
    f = open(p) if os.path.exists(p) else gzip.open(p + ".gz", "rt")
    for l in f:
        yield json.loads(l)


N = ["haiku", "gemini", "deepseek"]
T = ["invoice", "commission", "expenses", "payroll"]
Q = {i["id"]: i for i in json.load(open(os.path.join(H, "data", "questions.json")))["main"]}
r = {(x["id"], x["model"], x["cond"], x["sample"]): x for x in lines("main.jsonl")}
F = {i["id"]: i for i in json.load(open(os.path.join(RES, "followup_questions.json")))}
f = {(x["id"], x["model"], x["cond"]): x for x in lines("followup.jsonl")}
ok = lambda i, n, c, s=1: core.same(r[i, n, c, s]["answer"], Q[i]["answer"])
fok = lambda i, n, c: core.same(f[i, n, c]["answer"], F[i]["answer"])
fold = lambda i, n, c: core.same(f[i, n, c]["answer"], F[i]["old_answer"])
pc = lambda a, b: f"{100*a/b:.1f}%" if b else "-"


def table(h, rows):
    print("| " + " | ".join(h) + " |\n|" + "---|" * len(h))
    [print("| " + " | ".join(map(str, x)) + " |") for x in rows]
    print()


def head(t):
    print("\n### " + t + "\n")


if __name__ == "__main__":
    C = [
        ("blind", "alone"),
        ("mgr_answers", "sees answers"),
        ("mgr_reasons", "reads reasoning"),
        ("equals", "as an equal, own answer"),
        ("recheck", "rechecks itself"),
    ]
    head("Main: each model's own final answer, by condition")
    table(
        ["Model"] + [b for _, b in C],
        [[n] + [pc(sum(ok(i, n, c) for i in Q), 1000) for c, _ in C] for n in N],
    )
    head("Main: model by task")
    table(
        ["Model", "Task"] + [b for _, b in C],
        [
            [n, t] + [pc(sum(ok(i, n, c) for i in Q if Q[i]["category"] == t), 250) for c, _ in C]
            for n in N
            for t in T
        ],
    )
    rows, _ = core.score(list(Q.values()), N, r)
    head("Main: team by task")
    table(
        ["Team"] + T,
        [
            [core.LABEL[a]] + [f"{100*sum(x[a] for x in rows if x['stratum']==t)/250:.1f}%" for t in T]
            for a in core.ARMS
        ],
    )
    head("Main: change from own first answer (same model, sample 1)")
    table(
        [
            "Model",
            "Condition",
            "right stayed right",
            "right to wrong",
            "wrong to right",
            "wrong stayed wrong",
        ],
        [
            [n, b]
            + [
                sum(ok(i, n, "blind") == x and ok(i, n, c) == y for i in Q)
                for x, y in ((1, 1), (1, 0), (0, 1), (0, 0))
            ]
            for n in N
            for c, b in C[1:]
        ],
    )
    head("Main: manager by number of right workers")
    table(
        ["Manager", "Right workers", "Cases", "alone", "sees answers", "reads reasoning"],
        [
            [n, w, len(g)]
            + [pc(sum(ok(i, n, c) for i in g), len(g)) for c in ("blind", "mgr_answers", "mgr_reasons")]
            for n in N
            for w in (0, 1, 2)
            for g in [[i for i in Q if sum(ok(i, m, "blind") for m in N if m != n) == w]]
        ],
    )
    head("Main: how many of the three first answers were right")
    c = collections.Counter(sum(ok(i, n, "blind") for n in N) for i in Q)
    table(
        ["Right first answers", "Cases", "third vote", "three equals, vote", "manager reads reasoning"],
        [
            [k, c[k]]
            + [
                f"{100*sum(x[a] for x in rows if x['id'] in g)/len(g):.1f}%"
                for a in ("third_vote", "equals", "mgr_reasons")
            ]
            for k in (0, 1, 2, 3)
            for g in [{i for i in Q if sum(ok(i, n, "blind") for n in N) == k}]
        ],
    )
    head("Main: when exactly one worker is right, position of the right one")
    out = []
    for n in N:
        for p in (0, 1):
            g = [
                i
                for i in Q
                for o in [core.colleagues(i, n, N)]
                if ok(i, o[p], "blind") and not ok(i, o[1 - p], "blind")
            ]
            out.append(
                [
                    n,
                    f"colleague {p+1}",
                    len(g),
                    pc(sum(ok(i, n, "mgr_reasons") for i in g), len(g)),
                    pc(sum(ok(i, n, "mgr_answers") for i in g), len(g)),
                ]
            )
    table(["Manager", "Right one is", "Cases", "reads reasoning", "sees answers"], out)
    head("Main: size of wrong first answers")
    out = []
    for n in N:
        e = sorted(
            abs(int(r[i, n, "blind", 1]["answer"]) - Q[i]["exact"]) / abs(Q[i]["exact"])
            for i in Q
            if not ok(i, n, "blind") and r[i, n, "blind", 1]["answer"]
        )
        out.append(
            [
                n,
                len(e),
                f"{100*e[len(e)//2]:.1f}%",
                pc(sum(x < 0.01 for x in e), len(e)),
                pc(sum(x > 0.1 for x in e), len(e)),
            ]
        )
    table(["Model", "Wrong answers", "Median error", "off by under 1%", "off by over 10%"], out)
    head("Main: same model, three tries")
    table(
        ["Model", "0 of 3 right", "1", "2", "3"],
        [
            [n] + [c[k] for k in range(4)]
            for n in N
            for c in [collections.Counter(sum(ok(i, n, "blind", s) for s in (1, 2, 3)) for i in Q)]
        ],
    )
    head("Main: tokens, cost and time per call")
    g = collections.defaultdict(list)
    [g[x["model"], x["cond"]].append(x) for x in r.values()]
    table(
        ["Model", "Condition", "Calls", "Tokens in", "Tokens out", "USD per 1,000 calls", "Median seconds"],
        [
            [m, c, len(g[m, c])]
            + [round(sum(x[k] for x in g[m, c]) / len(g[m, c])) for k in ("tokens_in", "tokens_out")]
            + [
                f"{1000*sum(x['cost'] for x in g[m, c])/len(g[m, c]):.3f}",
                sorted(x["seconds"] for x in g[m, c])[len(g[m, c]) // 2],
            ]
            for m in N
            for c, _ in C
        ],
    )
    P = ["current", "both_old", "both_old_check", "one_old", "both_current"]
    head("Follow-up: accuracy by manager and task")
    table(
        ["Manager", "Task"] + P,
        [
            [n, t] + [pc(sum(fok(i, n, c) for i in F if F[i]["category"] == t), 125) for c in P]
            for n in N
            for t in T
        ],
    )
    head("Follow-up: outdated answer given, by manager and task")
    table(
        ["Manager", "Task", "both_old", "both_old_check"],
        [
            [n, t] + [pc(sum(fold(i, n, c) for i in F if F[i]["category"] == t), 125) for c in P[1:3]]
            for n in N
            for t in T
        ],
    )
    head("Follow-up: what managers with two outdated workers answered")
    table(
        ["Manager", "Condition", "right", "outdated answer", "other wrong answer"],
        [
            [n, c, a, b, 500 - a - b]
            for n in N
            for c in P[1:3]
            for a, b in [(sum(fok(i, n, c) for i in F), sum(fold(i, n, c) for i in F))]
        ],
    )
    head("Follow-up: change from own answer alone")
    table(
        [
            "Manager",
            "Condition",
            "right stayed right",
            "right to wrong",
            "wrong to right",
            "wrong stayed wrong",
        ],
        [
            [n, c]
            + [
                sum(fok(i, n, "current") == x and fok(i, n, c) == y for i in F)
                for x, y in ((1, 1), (1, 0), (0, 1), (0, 0))
            ]
            for n in N
            for c in P[1:]
        ],
    )
    head("Follow-up: workers with the outdated rule")
    table(
        ["Worker", "gave the exact outdated answer"],
        [[n, pc(sum(fold(i, n, "old") for i in F), 500)] for n in N],
    )
    head("Follow-up: cases where both workers gave the same outdated answer")
    table(
        [
            "Manager",
            "Cases",
            "alone",
            "both_old",
            "both_old_check",
            "outdated answer, both_old",
            "outdated answer, both_old_check",
        ],
        [
            [n, len(g)]
            + [pc(sum(fok(i, n, c) for i in g), len(g)) for c in P[:3]]
            + [pc(sum(fold(i, n, c) for i in g), len(g)) for c in P[1:3]]
            for n in N
            for g in [[i for i in F if all(fold(i, m, "old") for m in N if m != n)]]
        ],
    )
    head("All attempts in the main log")
    A = list(lines("calls_full.jsonl"))
    ts = lambda x: datetime.datetime.fromisoformat(x["sent_at"])
    kind = lambda x: (
        "follow-up pilot"
        if x["id"].startswith("fp-")
        else (
            "follow-up"
            if x["id"].startswith("fm-")
            else "verification" if x["id"].startswith("v-") else "main"
        )
    )
    table(
        ["Stage", "Attempts", "Failed attempts", "USD", "First sent (UTC)", "Last sent (UTC)"],
        [
            [
                k,
                len(g),
                sum("error" in x for x in g),
                f"{sum(x['cost_usd'] or 0 for x in g):.2f}",
                min(map(ts, g)).strftime("%H:%M:%S"),
                max(map(ts, g)).strftime("%H:%M:%S"),
            ]
            for k in ("verification", "main", "follow-up pilot", "follow-up")
            for g in [[x for x in A if kind(x) == k]]
            if g
        ],
    )
    print(collections.Counter(x["error"][:60] for x in A if "error" in x))
