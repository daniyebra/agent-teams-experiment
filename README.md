# Does a manager add anything over a third vote?

Two AI workers do a calculation. A third one makes the final call. Is the team better when the third reads the workers' work first (a manager), or when it works alone without seeing them and the majority wins (a third vote)? Same models, same questions, same number of calls.

This is the code and the full logs behind [How three AI agents made 65% fewer mistakes on 1,000 office tasks](https://afterhours-lab.pages.dev/lab/agent-teams/) on After Hours.

**Result.** On 1,000 generated office calculations, the manager who read the workers' reasoning got 96.5% right and the blind third vote got 90.0%, a difference of 6.5 points (95% interval 5.1 to 8.0). A manager who saw only the workers' answers got 81.2%. [RESULTS.md](RESULTS.md) has the rest, including a follow-up in which the workers were given an outdated rule.

## Files

| File | What it is |
|---|---|
| `RESULTS.md` | One-page summary of both experiments |
| `FOLLOWUP.md` | Protocol of the follow-up |
| `tasks.py` | Generates the cases and computes the answers |
| `core.py` | Prompts, answer reading, team scoring, intervals |
| `run.py`, `followup.py` | The two experiments. **Running them costs money** |
| `report_tables.py` | Rebuilds the extra tables from the logs, with no model calls |
| `questions.json`, `config.json` | The cases, and the models, hosts and budget |
| `results-2026-12-22/` | Every answer, request and reply |

To check the numbers without spending anything, run `python3 report_tables.py`. It needs only Python 3.

The rest of this page is the protocol.

Protocol v2, frozen 22 December 2026 after verification and before any full-run answer. The summary above and the notes on where files are stored were added afterwards; the frozen copy is in `snapshots`. Not publicly preregistered.

## The teams

Claude Haiku 5.5 (served by Anthropic), Gemini 3.1 Flash-Lite (Google Vertex) and DeepSeek V4.1 Flash 1214 (CoreWeave, fp8), all through OpenRouter. Each takes the lead role in turn and results are averaged. Default sampling settings. Hidden reasoning is off, so what an agent works out is what its colleagues can read. Results may not carry over to models that think before answering.

| Team | Calls |
|---|---:|
| One agent, one try | 1 |
| One agent, three tries, majority | 3 |
| Two workers and a third vote (blind) | 3 |
| Two workers and a manager who sees only their answers | 3 |
| Two workers and a manager who reads their reasoning | 3 |
| Three equals who read each other, then vote | 6 |
| Three agents who only recheck their own work, then vote | 6 |

A majority means two answers within one euro of each other. If all three differ, the lead's own answer stands.

## The questions

1,000 office calculations, 250 each: supplier invoices, sales commissions, travel expenses and weekly payroll. `tasks.py` generates them from fixed seeds and computes the exact answer, so no model can have seen them. Answers within one euro count as right. They are realistic in form but invented, with clear rules and no missing information, which real office work often lacks.

## The analysis, fixed in advance

- **Main comparison:** accuracy of the manager who reads the reasoning, minus the blind third vote. 95% interval from 5,000 resamples of questions within task type.
- If the interval includes zero, the report says the two could not be told apart.
- Everything else is descriptive: answers only, equals, rechecks, each model as manager, each task type, cost, and how often a manager overrules workers who agree when they are right and when they are wrong.
- Unreadable answers count as wrong. Nothing changes after the full run starts.
- Another 1,000 questions (`followup` in `questions.json`) are held back, unseen, for a follow-up.

## What changed before the full run, and why

1. First verification, MMLU-Pro business and economics exam questions with Claude Haiku 5.5, GPT-6 Luna and DeepSeek. Models scored about 90 to 100% on the 30 questions, too high for agents to disagree. DeepSeek's own endpoint was blocked by the account's privacy setting, DeepInfra was overloaded, and new accounts get only 20 requests a minute for GPT-6 Luna. Hosts were switched and Gemini 3.1 Flash-Lite replaced Luna.
2. Second verification, generated calculations with a 300-word limit: 96% right. Too easy.
3. Difficulty calibration on throwaway questions, looking only at first answers.
4. Third verification, 200-word limit: 87% right, just over the 85% limit set beforehand. The commission and payroll cases were made longer.
5. Fourth verification, fresh questions: 70% right, agents disagree on 68%. All checks passed.

The program reports only these checks during verification. Team comparisons were not computed until the full run was complete. Attempts 2 to 4 are in `results-2026-12-22`. The first attempt is left out of this public copy because it contains exam questions from MMLU-Pro, which is another group's dataset, and account details in the error messages. The OpenRouter account id in two error messages and the spending limit of the API key were also removed. The wording of one error message in `run.py` and of the paragraph on earlier papers was edited afterwards, also in the snapshots, so the fingerprints of those two files no longer match. The questions, prompts, answers and results are untouched.

## What gets logged

Everything goes into the results folder. The API key never does. The largest files are compressed (.gz).

- `calls_full.jsonl`: every attempt, including failures and retries, with the full request, the raw reply, response headers (minus cookies), times and cost.
- `main.jsonl` and `verification.jsonl`: one line per finished answer, used by the analysis.
- `spend.jsonl`: every dollar. `run_log.jsonl`: what the program printed, with times.
- `snapshots`: for each launch, a copy of the code, settings and questions, their fingerprints, and the public model listings with prices.

## Run it again

The finished run of 22 December 2026 is in `results-2026-12-22`, with `RESULTS.md` as the summary. Double-clicking `Run.command` starts a new, paid run in a new `results` folder. It asks for an OpenRouter key and stops itself at $29. `python3 followup.py` runs the follow-up described in `FOLLOWUP.md`.

## What it builds on

- [The Cost of Consensus](https://arxiv.org/abs/2605.00914): agents that recheck themselves matched or beat agents that debate. It has no manager.
- [The Selection Bottleneck](https://arxiv.org/abs/2603.20324): judges who read every answer beat voting, scored by AI judges on 42 tasks. No decision maker answers blind.
- [PACE](https://arxiv.org/abs/2611.17610): debate added little over extra samples, mainly on one small model. No manager.
- [Candidate supply and answer selection](https://arxiv.org/abs/2608.25937): a committee slightly beat voting while using about twice the tokens.

None of the papers checked compared the same decision maker blind and informed at the same number of calls. That is not proof that nobody has. They were checked in summary, not in full.
