# Does a manager add anything over a third vote?

**The manager who reads the work beat the blind third vote.** Manager minus third vote: +6.5 points (95% interval +5.1 to +8.0). 1000 questions. Total spend $14.58.

| Team | Calls | Accuracy | 95% interval | Cost per 1,000 questions |
|---|---:|---:|---:|---:|
| One agent, one try | 1 | 76.2% | 74.7 to 77.6 | $0.53 |
| One agent, three tries, majority | 3 | 83.7% | 82.4 to 84.9 | $1.57 |
| Two workers and a third vote (blind) | 3 | 90.0% | 88.4 to 91.5 | $1.59 |
| Two workers and a manager who sees their answers | 3 | 81.2% | 79.9 to 82.5 | $1.62 |
| Two workers and a manager who reads their reasoning | 3 | 96.5% | 95.7 to 97.2 | $1.75 |
| Three equals who read each other, then vote | 6 | 99.4% | 98.9 to 99.8 | $3.89 |
| Three agents who only recheck themselves, then vote | 6 | 94.0% | 92.8 to 95.2 | $3.32 |

## Each model alone

- haiku: 90.3% (88.5 to 92.1)
- gemini: 58.8% (55.8 to 61.7)
- deepseek: 79.4% (76.9 to 81.9)

## Secondary comparisons (descriptive, not corrected for multiple looks)

- mgr answers minus third vote: -8.8 points (95% interval -10.7 to -6.9)
- mgr reasons minus mgr answers: +15.3 points (95% interval +13.9 to +16.8)
- equals minus third vote: +9.5 points (95% interval +8.0 to +11.0)
- equals minus recheck: +5.4 points (95% interval +4.3 to +6.6)
- mgr reasons minus solo x3: +12.8 points (95% interval +11.6 to +14.1)
- third vote minus solo x3: +6.3 points (95% interval +5.0 to +7.6)
- solo x3 minus solo: +7.5 points (95% interval +6.5 to +8.5)
- third vote minus solo:haiku: -0.3 points (95% interval -2.1 to +1.4)
- mgr reasons minus solo:haiku: +6.2 points (95% interval +4.6 to +7.8)
- equals minus solo:haiku: +9.1 points (95% interval +7.3 to +10.9)

## Manager minus third vote, by who manages and by subject

- haiku: +3.2 points (95% interval +1.4 to +5.0)
- gemini: +8.5 points (95% interval +6.3 to +10.7)
- deepseek: +7.9 points (95% interval +5.7 to +10.1)
- commission: +12.5 points (95% interval +9.2 to +16.0)
- expenses: +6.4 points (95% interval +3.5 to +9.5)
- invoice: +1.7 points (95% interval -0.3 to +3.9)
- payroll: +5.5 points (95% interval +2.8 to +8.4)

## Where the difference comes from

| Workers | Cases | Manager alone, blind | Third vote | Manager sees answers | Manager reads reasoning |
|---|---:|---:|---:|---:|---:|
| workers agree, right | 1732 | 75.7% | 100.0% | 79.3% | 99.5% |
| workers agree, wrong | 7 | 100.0% | 0.0% | 71.4% | 57.1% |
| workers split, neither right | 156 | 78.8% | 78.8% | 81.4% | 77.6% |
| workers split, one right | 1105 | 76.4% | 76.4% | 84.2% | 94.8% |

## How often each manager overrules two workers who agree

- haiku: overrides workers who agree and are right 1/472; overrides workers who agree and are wrong 4/5
- gemini: overrides workers who agree and are right 5/728; overrides workers who agree and are wrong 0/1
- deepseek: overrides workers who agree and are right 3/532; overrides workers who agree and are wrong 0/1
