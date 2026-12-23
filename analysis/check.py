"""Rebuilds the cases and the published results from scratch and compares them with the saved ones. No model calls.

Usage: python3 analysis/check.py
"""

import gzip
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS = os.path.join(ROOT, "results", "2026-12-22")
sys.path.insert(0, os.path.join(ROOT, "experiment"))
os.environ.setdefault("AGENTCMP_OUT", RESULTS)
import core
import followup
import run
import tasks


def load_json(*path):
    with open(os.path.join(*path), encoding="utf-8") as f:
        return json.load(f)


def load_answers(name):
    with gzip.open(os.path.join(RESULTS, name), "rt", encoding="utf-8") as f:
        rows = [json.loads(line) for line in f]
    return {(r["id"], r["model"], r["cond"], r["sample"]): r for r in rows}


def main():
    questions = load_json(ROOT, "data", "questions.json")
    follow_cases = load_json(RESULTS, "followup_questions.json")
    answers, follow_answers = load_answers("main.jsonl.gz"), load_answers("followup.jsonl.gz")
    replies = list(answers.values()) + list(follow_answers.values())
    as_saved = lambda result: json.loads(json.dumps(result))  # tuples and lists compare equal

    checks = {
        "main cases match the generator": tasks.make(250, "main-1", "m") == questions["main"],
        "follow-up cases match the generator": tasks.make_pairs(125, "follow-main-1", "fm") == follow_cases,
        "saved answers match the reply texts": all(
            core.read_answer(r["text"]) == r["answer"] for r in replies
        ),
        "main results match results.json": as_saved(core.analyse(questions["main"], run.NAMES, answers))
        == load_json(RESULTS, "results.json"),
        "follow-up results match followup_results.json": as_saved(
            followup.analyse(follow_cases, follow_answers)
        )
        == load_json(RESULTS, "followup_results.json"),
    }
    for name, passed in checks.items():
        print("PASS" if passed else "FAIL", name)
    sys.exit(0 if all(checks.values()) else 1)


if __name__ == "__main__":
    main()
