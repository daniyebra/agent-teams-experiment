# Results, 22 December 2026

Total spend $20.45 by the program's ledger, $20.36 by OpenRouter's count. 30,000 answers in the two main experiments, plus tests.

## Main run: 1,000 cases
A manager who reads two workers' reasoning beat a blind third vote: 96.5% against 90.0%, +6.5 points (95% interval +5.1 to +8.0). Recomputed with separate code: same result. Full tables in `results-2026-12-22/REPORT.md`.

- Manager who sees only the answers: 81.2%, 8.8 points below the vote.
- Three equals who read each other, then vote: 99.4%, at six calls instead of three.
- Best model alone (Haiku) 90.3%, three tries 94.4%. The managed team was 2.1 points above that (+0.8 to +3.5), and cost more.
- Calling the manager only when the workers disagree would have given 96.7% with 2.4 calls per case (computed afterwards).

## Follow-up: 500 cases, workers given one outdated rule
Managers averaged 85.9% with two outdated workers, against 78.6% alone: +7.3 points (+4.7 to +10.0).

- By model, against working alone: Haiku -9.6 (-13.6 to -5.6), DeepSeek +8.2 (+3.8 to +12.8), Gemini +23.4 (+18.6 to +28.2).
- One outdated and one current worker: 94.2%. Both current: 97.0%.
- An added instruction to check every rule: +0.1 points (-1.9 to +2.1).
- When both workers gave the same outdated answer (867 cases), a vote would always be wrong. The manager was right in 89.7%.

## Decision
The work stopped with about $9.50 of the $30 unspent. Both planned questions have clear answers, and more runs on the same models would narrow the intervals without changing the conclusions. The best next experiment is whether a strong manager keeps its accuracy if it commits to its own answer before reading the team's.
