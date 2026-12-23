# Does an AI team need a manager?

Two AI agents each work out the same office calculation, such as a week's pay. A third agent settles the final answer. Should it read their work first and decide, like a **manager**? Or should it work alone without seeing theirs, so that the majority wins, like a **third vote**? Both cost three calls.

Write-up: [How three AI agents made 65% fewer mistakes on 1,000 office tasks](https://afterhours-lab.pages.dev/lab/agent-teams/)

## Results

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="charts/teams-dark.svg">
  <img src="charts/teams-light.svg" alt="Accuracy of seven team setups on 1,000 cases. The manager who reads the working gets 96.5%, the blind third vote 90.0%.">
</picture>

- **The manager won by 6.5 points** (95% interval 5.1 to 8.0): 96.5% right against 90.0%. This was the one main comparison, fixed before the run.
- **The manager needs to see the working.** Shown only the two answers, it dropped to 81.2%, below the vote.
- **Three equals who read each other did best**, at 99.4%, with twice the calls and 2.2 times the cost.

| Team | Calls | Correct | Cost per 1,000 cases |
|---|---:|---:|---:|
| One agent, one try | 1 | 76.2% | $0.53 |
| One agent, three tries, majority | 3 | 83.7% | $1.57 |
| **Two workers and a blind third vote** | 3 | **90.0%** | $1.59 |
| Two workers and a manager who sees only their answers | 3 | 81.2% | $1.62 |
| **Two workers and a manager who reads their working** | 3 | **96.5%** | $1.75 |
| Three agents who recheck their own work, then vote | 6 | 94.0% | $3.32 |
| Three equals who read each other, then vote | 6 | 99.4% | $3.89 |

### What if both workers have an outdated rule?

In a second experiment, 500 new cases gave both workers one rule from "last year", such as an old hotel limit. Only the manager had the current rules, and nobody warned it.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="charts/outdated-rule-dark.svg">
  <img src="charts/outdated-rule-light.svg" alt="Accuracy on 500 cases. Alone 78.6%, with two outdated workers 85.9%, with one outdated worker 94.2%, with two current workers 97.0%.">
</picture>

- **Misinformed colleagues still helped on average**: +7.3 points against working alone (4.7 to 10.0). This was the main comparison of the second experiment, also fixed in advance.
- **Telling the manager to check every rule changed nothing measurable**: +0.1 points (−1.9 to +2.1).

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="charts/outdated-rule-by-model-dark.svg">
  <img src="charts/outdated-rule-by-model-light.svg" alt="Change with two outdated workers: Gemini +23.4 points, DeepSeek +8.2, Haiku -9.6.">
</picture>

Claude Haiku 5.5, the best model on its own, fell by 9.6 points (−13.6 to −5.6). This split was noticed after seeing the data, so it needs its own test.

[Full results](docs/results.md) · [All tables](docs/extra-tables.md)

## An example

An employee is owed €853.24 for the week ([`m-payroll-017`](data/questions.json)). Working alone, the three models answered:

| Haiku | DeepSeek | Gemini |
|---:|---:|---:|
| €860 | €853 | €875 |

All three disagree, so with Haiku as the lead the vote falls back on its €860, which is wrong. As a manager reading the other two, Haiku answered €853 and explained why:

> Colleague 2 miscounted total paid hours as 50.5 (the correct figure is 49.5), which inflated the base and overtime.

Managers' explanations are not always this reliable. In case `fm-expenses-083`, a manager wrote "I verified each line independently" after using the outdated hotel limit.

## How it works

- **Tasks.** 1,000 generated cases: supplier invoices, sales commissions, travel expenses and weekly payroll. Code computes the exact answer. Within €1 counts as right.
- **Models.** Claude Haiku 5.5, Gemini 3.1 Flash-Lite and DeepSeek V4.1 Flash, through OpenRouter, with hidden reasoning off. Each takes the lead role in turn, and results are averaged.
- **Date and cost.** 22 December 2026, $20.45 in total, including trial runs.

The [protocol](docs/protocol.md) has the rules set in advance and everything that changed before the full run. The second experiment has [its own](docs/followup-protocol.md).

## Limits

- The cases are invented, with clear rules and one right answer. Real office work is messier.
- Difficulty was tuned until the models disagreed often. On easier work the gap could be much smaller.
- Three small models, one prompt per role, one evening.
- Everything beyond the two main comparisons is descriptive.

## Check it yourself

You need Python 3 and nothing else. These commands make no model calls:

```sh
python3 analysis/check.py    # rebuilds the cases and both sets of results, and compares them with the saved ones
python3 analysis/tables.py   # prints all the extra tables
python3 analysis/charts.py   # redraws the charts
```

To run the experiments again, you need an OpenRouter key. **This costs money**, about $20 in total. The program stops itself at $29.

```sh
python3 experiment/run.py        # main experiment, asks before the full run
python3 experiment/followup.py   # second experiment
```

## What's here

```text
experiment/   case generator, prompts, scoring and the two runners
analysis/     check, tables and charts, all from the saved logs
data/         the cases of the main experiment
results/      every request, reply and cost from 22 December 2026
docs/         protocols, full results, and a guide to the logs
charts/       the charts on this page
```

[Guide to the logs](docs/logs.md), including what was removed before publishing.
