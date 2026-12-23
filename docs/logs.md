# Guide to the logs

Everything from the run on 22 December 2026 is in [`results/2026-12-22`](../results/2026-12-22). Files ending in `.gz` are compressed. The scripts in `analysis/` read them directly.

| File | What it is |
|---|---|
| `main.jsonl.gz` | The 21,000 answers of the main experiment, with text, cost, tokens and time |
| `followup.jsonl.gz`, `followup_questions.json` | The 9,000 answers of the second experiment, and its cases with both versions of the rule |
| `followup_pilot.jsonl.gz`, `followup_pilot_questions.json` | A 20-case pilot of the second experiment |
| `verification.jsonl.gz` | The verification attempt that passed |
| `calls_full.jsonl.gz` | Every attempt from the passing verification onwards, failures included, with the full request and reply |
| `REPORT.md`, `results.json`, `followup_results.json` | What the programs wrote at the end |
| `spend.jsonl.gz`, `run_log.jsonl`, `*_console.txt` | Spending, and what the programs printed |
| `snapshots.tar.gz` | The code, settings, cases and model prices at each launch |
| `archive.tar.gz` | Verification attempts 2 and 3, and the difficulty calibration |

## Finding a case

Each answer is identified by `id`, `model`, `cond` and `sample`. A few lines of Python print one:

```python
import gzip, json
for line in gzip.open("results/2026-12-22/main.jsonl.gz", "rt"):
    r = json.loads(line)
    if (r["id"], r["model"], r["cond"]) == ("m-payroll-017", "haiku", "mgr_reasons"):
        print(r["text"])
```

| `cond` | Main experiment |
|---|---|
| `blind` | Works alone. `sample` runs from 1 to 3 |
| `mgr_answers`, `mgr_reasons` | Manager who sees only the answers, or reads the working |
| `equals` | Reads its own first try and the other two, then revises |
| `recheck` | Reads only its own first try, then revises |

| `cond` | Second experiment |
|---|---|
| `current`, `old` | Works alone with the current rule, or the outdated one |
| `both_old`, `both_old_check` | Manager of two outdated workers, without or with the instruction to check |
| `one_old`, `both_current` | Manager of one outdated worker, or none |

The third vote isn't stored. It is computed from the three `blind` answers with `sample` 1.

## Changed before publishing

No question, prompt, answer or result was changed. These things were:

- **Left out:** the first verification attempt. It used exam questions from MMLU-Pro, another group's dataset, and its error messages held account details.
- **Removed:** an OpenRouter account id in two error messages, the key's spending limit in the program output, and local folder paths in two files. The API key was never logged.
- **Reworded:** one error message in `run.py` and one paragraph on earlier papers, also in the snapshots. The fingerprints saved for those two files no longer match.
- **Reorganised:** the code in `experiment/` was reformatted and moved into folders after the run. `analysis/check.py` confirms that it gives the same cases and results. The snapshots keep the original layout.
