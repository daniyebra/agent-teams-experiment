# Protocol of the main experiment

Does a manager who reads two workers' work beat a blind third vote, with the same models, the same cases and the same number of calls?

Protocol v2, frozen 22 December 2026 after verification and before any full-run answer. Notes on files were edited afterwards. A copy from the start of the run is in `results/2026-12-22/snapshots.tar.gz`. Not publicly preregistered.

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

1,000 office calculations, 250 each: supplier invoices, sales commissions, travel expenses and weekly payroll. [`tasks.py`](../experiment/tasks.py) generates them from fixed seeds and computes the exact answer, so no model can have seen them. Answers within one euro count as right. They are realistic in form but invented, with clear rules and no missing information, which real office work often lacks.

## The analysis, fixed in advance

- **Main comparison:** accuracy of the manager who reads the reasoning, minus the blind third vote. 95% interval from 5,000 resamples of questions within task type.
- If the interval includes zero, the report says the two could not be told apart.
- Everything else is descriptive: answers only, equals, rechecks, each model as manager, each task type, cost, and how often a manager overrules workers who agree when they are right and when they are wrong.
- Unreadable answers count as wrong. Nothing changes after the full run starts.
- Another 1,000 questions (`followup` in `questions.json`) are held back, unseen, for a follow-up. They were never used: the second experiment generated its own cases.

## What changed before the full run, and why

1. First verification, MMLU-Pro business and economics exam questions with Claude Haiku 5.5, GPT-6 Luna and DeepSeek. Models scored about 90 to 100% on the 30 questions, too high for agents to disagree. DeepSeek's own endpoint was blocked by the account's privacy setting, DeepInfra was overloaded, and new accounts get only 20 requests a minute for GPT-6 Luna. Hosts were switched and Gemini 3.1 Flash-Lite replaced Luna.
2. Second verification, generated calculations with a 300-word limit: 96% right. Too easy.
3. Difficulty calibration on throwaway questions, looking only at first answers.
4. Third verification, 200-word limit: 87% right, just over the 85% limit set beforehand. The commission and payroll cases were made longer.
5. Fourth verification, fresh questions: 70% right, agents disagree on 68%. All checks passed.

The program reports only these checks during verification. Team comparisons were not computed until the full run was complete. Attempts 2 to 4 are in the [logs](logs.md).

## What it builds on

- [The Cost of Consensus](https://arxiv.org/abs/2605.00914): agents that recheck themselves matched or beat agents that debate. It has no manager.
- [The Selection Bottleneck](https://arxiv.org/abs/2603.20324): judges who read every answer beat voting, scored by AI judges on 42 tasks. No decision maker answers blind.
- [PACE](https://arxiv.org/abs/2611.17610): debate added little over extra samples, mainly on one small model. No manager.
- [Candidate supply and answer selection](https://arxiv.org/abs/2608.25937): a committee slightly beat voting while using about twice the tokens.

None of the papers checked compared the same decision maker blind and informed at the same number of calls. That is not proof that nobody has. They were checked in summary, not in full.
