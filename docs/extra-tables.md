# Extra tables

Built from the logs by [`analysis/tables.py`](../analysis/tables.py). None of these were planned as tests. Read them as leads, not findings.

### Main: each model's own final answer, by condition

| Model | alone | sees answers | reads reasoning | as an equal, own answer | rechecks itself |
|---|---|---|---|---|---|
| haiku | 90.3% | 89.9% | 96.5% | 99.2% | 92.3% |
| gemini | 58.8% | 62.7% | 96.3% | 97.9% | 68.0% |
| deepseek | 79.4% | 91.0% | 96.7% | 98.1% | 86.2% |


### Main: model by task

| Model | Task | alone | sees answers | reads reasoning | as an equal, own answer | rechecks itself |
|---|---|---|---|---|---|---|
| haiku | invoice | 96.4% | 93.2% | 97.2% | 99.6% | 96.4% |
| haiku | commission | 87.6% | 88.8% | 95.6% | 99.2% | 89.2% |
| haiku | expenses | 86.0% | 86.4% | 96.4% | 99.2% | 90.0% |
| haiku | payroll | 91.2% | 91.2% | 96.8% | 98.8% | 93.6% |
| gemini | invoice | 64.8% | 57.6% | 96.8% | 98.8% | 76.8% |
| gemini | commission | 38.8% | 54.8% | 94.4% | 97.2% | 48.0% |
| gemini | expenses | 70.0% | 79.2% | 96.8% | 98.0% | 81.6% |
| gemini | payroll | 61.6% | 59.2% | 97.2% | 97.6% | 65.6% |
| deepseek | invoice | 89.2% | 94.8% | 97.2% | 96.8% | 91.2% |
| deepseek | commission | 68.0% | 90.0% | 93.2% | 97.6% | 75.6% |
| deepseek | expenses | 82.0% | 85.2% | 98.0% | 98.8% | 87.2% |
| deepseek | payroll | 78.4% | 94.0% | 98.4% | 99.2% | 90.8% |


### Main: team by task

| Team | invoice | commission | expenses | payroll |
|---|---|---|---|---|
| One agent, one try | 83.5% | 64.8% | 79.3% | 77.1% |
| One agent, three tries, majority | 90.8% | 71.3% | 87.6% | 84.9% |
| Two workers and a third vote (blind) | 95.3% | 81.9% | 90.7% | 92.0% |
| Two workers and a manager who sees their answers | 81.9% | 77.9% | 83.6% | 81.5% |
| Two workers and a manager who reads their reasoning | 97.1% | 94.4% | 97.1% | 97.5% |
| Three equals who read each other, then vote | 99.6% | 99.2% | 99.7% | 99.2% |
| Three agents who only recheck themselves, then vote | 97.3% | 88.1% | 95.1% | 95.5% |


### Main: change from own first answer (same model, sample 1)

| Model | Condition | right stayed right | right to wrong | wrong to right | wrong stayed wrong |
|---|---|---|---|---|---|
| haiku | sees answers | 831 | 72 | 68 | 29 |
| haiku | reads reasoning | 876 | 27 | 89 | 8 |
| haiku | as an equal, own answer | 903 | 0 | 89 | 8 |
| haiku | rechecks itself | 898 | 5 | 25 | 72 |
| gemini | sees answers | 414 | 174 | 213 | 199 |
| gemini | reads reasoning | 568 | 20 | 395 | 17 |
| gemini | as an equal, own answer | 579 | 9 | 400 | 12 |
| gemini | rechecks itself | 559 | 29 | 121 | 291 |
| deepseek | sees answers | 734 | 60 | 176 | 30 |
| deepseek | reads reasoning | 768 | 26 | 199 | 7 |
| deepseek | as an equal, own answer | 792 | 2 | 189 | 17 |
| deepseek | rechecks itself | 788 | 6 | 74 | 132 |


### Main: manager by number of right workers

| Manager | Right workers | Cases | alone | sees answers | reads reasoning |
|---|---|---|---|---|---|
| haiku | 0 | 90 | 87.8% | 88.9% | 84.4% |
| haiku | 1 | 438 | 88.4% | 89.7% | 95.4% |
| haiku | 2 | 472 | 92.6% | 90.3% | 99.8% |
| gemini | 0 | 32 | 65.6% | 50.0% | 65.6% |
| gemini | 1 | 239 | 54.4% | 59.8% | 91.2% |
| gemini | 2 | 729 | 59.9% | 64.2% | 99.3% |
| deepseek | 0 | 41 | 73.2% | 87.8% | 68.3% |
| deepseek | 1 | 427 | 76.6% | 92.3% | 96.0% |
| deepseek | 2 | 532 | 82.1% | 90.2% | 99.4% |


### Main: how many of the three first answers were right

| Right first answers | Cases | third vote | three equals, vote | manager reads reasoning |
|---|---|---|---|---|
| 0 | 11 | 0.0% | 90.9% | 78.8% |
| 1 | 130 | 31.5% | 97.2% | 86.7% |
| 2 | 422 | 99.9% | 99.8% | 96.8% |
| 3 | 437 | 100.0% | 100.0% | 99.6% |


### Main: when exactly one worker is right, position of the right one

| Manager | Right one is | Cases | reads reasoning | sees answers |
|---|---|---|---|---|
| haiku | colleague 1 | 225 | 94.7% | 88.4% |
| haiku | colleague 2 | 213 | 96.2% | 91.1% |
| gemini | colleague 1 | 113 | 91.2% | 60.2% |
| gemini | colleague 2 | 126 | 91.3% | 59.5% |
| deepseek | colleague 1 | 215 | 97.7% | 92.1% |
| deepseek | colleague 2 | 212 | 94.3% | 92.5% |


### Main: size of wrong first answers

| Model | Wrong answers | Median error | off by under 1% | off by over 10% |
|---|---|---|---|---|
| haiku | 97 | 0.8% | 55.7% | 14.4% |
| gemini | 412 | 1.5% | 41.5% | 13.1% |
| deepseek | 206 | 1.9% | 32.0% | 15.0% |


### Main: same model, three tries

| Model | 0 of 3 right | 1 | 2 | 3 |
|---|---|---|---|---|
| haiku | 18 | 44 | 151 | 787 |
| gemini | 145 | 249 | 313 | 293 |
| deepseek | 24 | 111 | 303 | 562 |


### Main: tokens, cost and time per call

| Model | Condition | Calls | Tokens in | Tokens out | USD per 1,000 calls | Median seconds |
|---|---|---|---|---|---|---|
| haiku | blind | 3000 | 599 | 661 | 0.391 | 3.01 |
| haiku | mgr_answers | 1000 | 684 | 667 | 0.402 | 3.06 |
| haiku | mgr_reasons | 1000 | 1659 | 616 | 0.474 | 2.85 |
| haiku | equals | 1000 | 2355 | 562 | 0.517 | 2.67 |
| haiku | recheck | 1000 | 1302 | 585 | 0.423 | 2.65 |
| gemini | blind | 3000 | 489 | 533 | 0.921 | 1.81 |
| gemini | mgr_answers | 1000 | 563 | 554 | 0.972 | 1.89 |
| gemini | mgr_reasons | 1000 | 1722 | 522 | 1.214 | 1.82 |
| gemini | equals | 1000 | 2280 | 526 | 1.360 | 1.82 |
| gemini | recheck | 1000 | 1055 | 530 | 1.058 | 1.78 |
| deepseek | blind | 3000 | 425 | 367 | 0.261 | 1.76 |
| deepseek | mgr_answers | 1000 | 489 | 462 | 0.302 | 1.96 |
| deepseek | mgr_reasons | 1000 | 1413 | 338 | 0.369 | 1.61 |
| deepseek | equals | 1000 | 1800 | 331 | 0.420 | 1.55 |
| deepseek | recheck | 1000 | 819 | 334 | 0.243 | 1.54 |


### Follow-up: accuracy by manager and task

| Manager | Task | current | both_old | both_old_check | one_old | both_current |
|---|---|---|---|---|---|---|
| haiku | invoice | 96.0% | 98.4% | 94.4% | 96.8% | 96.8% |
| haiku | commission | 90.4% | 79.2% | 76.8% | 89.6% | 96.8% |
| haiku | expenses | 88.8% | 66.4% | 75.2% | 96.8% | 96.0% |
| haiku | payroll | 94.4% | 87.2% | 86.4% | 97.6% | 100.0% |
| gemini | invoice | 63.2% | 92.8% | 92.0% | 93.6% | 98.4% |
| gemini | commission | 46.4% | 63.2% | 58.4% | 88.8% | 97.6% |
| gemini | expenses | 68.0% | 95.2% | 93.6% | 93.6% | 93.6% |
| gemini | payroll | 76.0% | 96.0% | 95.2% | 99.2% | 98.4% |
| deepseek | invoice | 87.2% | 96.8% | 97.6% | 97.6% | 100.0% |
| deepseek | commission | 73.6% | 84.0% | 76.0% | 84.8% | 92.8% |
| deepseek | expenses | 80.0% | 77.6% | 88.0% | 92.8% | 95.2% |
| deepseek | payroll | 79.2% | 94.4% | 98.4% | 99.2% | 98.4% |


### Follow-up: outdated answer given, by manager and task

| Manager | Task | both_old | both_old_check |
|---|---|---|---|
| haiku | invoice | 0.0% | 2.4% |
| haiku | commission | 3.2% | 3.2% |
| haiku | expenses | 28.0% | 17.6% |
| haiku | payroll | 11.2% | 7.2% |
| gemini | invoice | 0.0% | 0.0% |
| gemini | commission | 0.8% | 0.0% |
| gemini | expenses | 0.0% | 0.0% |
| gemini | payroll | 0.8% | 1.6% |
| deepseek | invoice | 0.0% | 0.0% |
| deepseek | commission | 4.8% | 10.4% |
| deepseek | expenses | 11.2% | 1.6% |
| deepseek | payroll | 3.2% | 0.8% |


### Follow-up: what managers with two outdated workers answered

| Manager | Condition | right | outdated answer | other wrong answer |
|---|---|---|---|---|
| haiku | both_old | 414 | 53 | 33 |
| haiku | both_old_check | 416 | 38 | 46 |
| gemini | both_old | 434 | 2 | 64 |
| gemini | both_old_check | 424 | 2 | 74 |
| deepseek | both_old | 441 | 24 | 35 |
| deepseek | both_old_check | 450 | 16 | 34 |


### Follow-up: change from own answer alone

| Manager | Condition | right stayed right | right to wrong | wrong to right | wrong stayed wrong |
|---|---|---|---|---|---|
| haiku | both_old | 383 | 79 | 31 | 7 |
| haiku | both_old_check | 384 | 78 | 32 | 6 |
| haiku | one_old | 441 | 21 | 35 | 3 |
| haiku | both_current | 450 | 12 | 37 | 1 |
| gemini | both_old | 290 | 27 | 144 | 39 |
| gemini | both_old_check | 281 | 36 | 143 | 40 |
| gemini | one_old | 304 | 13 | 165 | 18 |
| gemini | both_current | 307 | 10 | 178 | 5 |
| deepseek | both_old | 351 | 49 | 90 | 10 |
| deepseek | both_old_check | 363 | 37 | 87 | 13 |
| deepseek | one_old | 378 | 22 | 90 | 10 |
| deepseek | both_current | 389 | 11 | 94 | 6 |


### Follow-up: workers with the outdated rule

| Worker | gave the exact outdated answer |
|---|---|
| haiku | 91.2% |
| gemini | 58.2% |
| deepseek | 79.4% |


### Follow-up: cases where both workers gave the same outdated answer

| Manager | Cases | alone | both_old | both_old_check | outdated answer, both_old | outdated answer, both_old_check |
|---|---|---|---|---|---|---|
| haiku | 237 | 92.8% | 87.8% | 91.6% | 8.9% | 5.5% |
| gemini | 364 | 65.1% | 89.6% | 87.9% | 0.5% | 0.5% |
| deepseek | 266 | 84.2% | 91.7% | 93.6% | 3.8% | 3.0% |


### All attempts in the main log

| Stage | Attempts | Failed attempts | USD | First sent (UTC) | Last sent (UTC) |
|---|---|---|---|---|---|
| verification | 840 | 0 | 0.49 | 22:16:31 | 22:17:50 |
| main | 21025 | 25 | 12.53 | 22:18:26 | 22:50:47 |
| follow-up pilot | 360 | 0 | 0.22 | 22:52:24 | 22:52:58 |
| follow-up | 9000 | 0 | 5.64 | 22:53:30 | 23:06:56 |

Counter({'ConnectionResetError: [Errno 104] Connection reset by peer': 24, 'HTTP 503: {"error":{"message":"Provider returned error","cod': 1})
