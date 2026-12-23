# Full results

95% intervals are in brackets. They come from resampling the cases, so they say nothing about other models, prompts or tasks. **Planned** means fixed in writing before the data was collected. Everything else is descriptive, with no correction for looking at many comparisons.

## Main experiment: 1,000 cases

**Planned:** manager who reads the working minus blind third vote = **+6.5 points (+5.1 to +8.0)**.

| Team | Calls | Correct | 95% interval | Cost per 1,000 cases |
|---|---:|---:|---:|---:|
| One agent, one try | 1 | 76.2% | 74.7 to 77.6 | $0.53 |
| One agent, three tries, majority | 3 | 83.7% | 82.4 to 84.9 | $1.57 |
| Two workers and a third vote (blind) | 3 | 90.0% | 88.4 to 91.5 | $1.59 |
| Two workers and a manager who sees their answers | 3 | 81.2% | 79.9 to 82.5 | $1.62 |
| Two workers and a manager who reads their reasoning | 3 | 96.5% | 95.7 to 97.2 | $1.75 |
| Three equals who read each other, then vote | 6 | 99.4% | 98.9 to 99.8 | $3.89 |
| Three agents who only recheck themselves, then vote | 6 | 94.0% | 92.8 to 95.2 | $3.32 |

### Each model alone

| Model | Correct |
|---|---:|
| Haiku | 90.3% (88.5 to 92.1) |
| Gemini | 58.8% (55.8 to 61.7) |
| DeepSeek | 79.4% (76.9 to 81.9) |

### Other comparisons

| Comparison | Points |
|---|---:|
| Manager sees answers minus third vote | -8.8 (-10.7 to -6.9) |
| Manager reads working minus manager sees answers | +15.3 (+13.9 to +16.8) |
| Equals minus third vote | +9.5 (+8.0 to +11.0) |
| Equals minus recheck | +5.4 (+4.3 to +6.6) |
| Manager reads working minus one agent, three tries | +12.8 (+11.6 to +14.1) |
| Third vote minus one agent, three tries | +6.3 (+5.0 to +7.6) |
| One agent, three tries minus one try | +7.5 (+6.5 to +8.5) |
| Third vote minus Haiku alone | -0.3 (-2.1 to +1.4) |
| Manager reads working minus Haiku alone | +6.2 (+4.6 to +7.8) |
| Equals minus Haiku alone | +9.1 (+7.3 to +10.9) |

### Manager minus third vote, by manager and by task

| Comparison | Points |
|---|---:|
| Haiku | +3.2 (+1.4 to +5.0) |
| Gemini | +8.5 (+6.3 to +10.7) |
| DeepSeek | +7.9 (+5.7 to +10.1) |
| Commission | +12.5 (+9.2 to +16.0) |
| Expenses | +6.4 (+3.5 to +9.5) |
| Invoice | +1.7 (-0.3 to +3.9) |
| Payroll | +5.5 (+2.8 to +8.4) |

### Where the difference comes from

Each of the 1,000 cases counts three times, once for each manager.

| Workers | Cases | Manager alone, blind | Third vote | Manager sees answers | Manager reads working |
|---|---:|---:|---:|---:|---:|
| workers agree, right | 1732 | 75.7% | 100.0% | 79.3% | 99.5% |
| workers agree, wrong | 7 | 100.0% | 0.0% | 71.4% | 57.1% |
| workers split, neither right | 156 | 78.8% | 78.8% | 81.4% | 77.6% |
| workers split, one right | 1105 | 76.4% | 76.4% | 84.2% | 94.8% |

The gain comes from the cases where the workers disagree and one is right. When both are right, the manager almost never spoils it. Two workers agreed on a wrong answer only 7 times, which is why the second experiment exists.

## Second experiment: 500 cases with an outdated rule

**Planned:** both workers outdated minus working alone = **+7.3 (+4.7 to +10.0) points**.

| Situation | Correct | Gave the outdated answer |
|---|---:|---:|
| Alone | 78.6% (76.5 to 80.6) | - |
| Both workers outdated | 85.9% (84.3 to 87.5) | 5.3% (4.3 to 6.4) |
| Both outdated, told to check | 86.0% (84.4 to 87.5) | 3.7% (2.9 to 4.7) |
| One outdated | 94.2% (92.9 to 95.5) | 0.0% (0.0 to 0.0) |
| Both current | 97.0% (96.0 to 97.9) | 0.0% (0.0 to 0.0) |

| Comparison | Points |
|---|---:|
| Told to check minus not told | +0.1 (-1.9 to +2.1) |
| One outdated worker minus alone | +15.6 (+13.6 to +17.5) |
| Both current minus alone | +18.4 (+16.5 to +20.3) |

### By managing model

Noticed after seeing the data.

| Manager | Alone | Both workers outdated | Both outdated, told to check | One outdated | Both current |
|---|---:|---:|---:|---:|---:|
| Haiku | 92.4% (90.0 to 94.6) | 82.8% (79.6 to 85.8) | 83.2% (79.8 to 86.4) | 95.2% (93.2 to 97.0) | 97.4% (96.0 to 98.8) |
| Gemini | 63.4% (59.2 to 67.4) | 86.8% (84.0 to 89.4) | 84.8% (81.8 to 87.6) | 93.8% (91.6 to 95.8) | 97.0% (95.4 to 98.4) |
| DeepSeek | 80.0% (76.6 to 83.4) | 88.2% (85.4 to 91.0) | 90.0% (87.4 to 92.6) | 93.6% (91.4 to 95.6) | 96.6% (95.0 to 98.0) |

Change with two outdated workers: Haiku −9.6 (−13.6 to −5.6), DeepSeek +8.2 (+3.8 to +12.8), Gemini +23.4 (+18.6 to +28.2).

### When both workers gave exactly the same outdated answer

This happened in 867 of 1,500 situations. A vote would be wrong every time. The managers were right in 89.7%, against 78.5% for the same models alone.

## Noticed afterwards, worth testing

- Calling the manager only when the two workers disagree would have scored 96.7% with 2.4 calls per case.
- Haiku asked three times scored 94.4% for $1.17 per 1,000 cases, so one strong model is a serious rival to a team.
- Would a strong manager keep its accuracy if it wrote down its own answer before reading the team's?
