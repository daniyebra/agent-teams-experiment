# Protocol of the second experiment: does the manager catch a mistake both workers share?

Frozen 22 December 2026, after the main result and a 20-question pilot that checked plumbing and cost only.

**Why.** In the main run the manager who read the reasoning beat the blind third vote by 6.5 points. But two workers agreed on a wrong answer in only 7 of 3,000 cases. In a real office people often share the same outdated information. A vote cannot recover from that. Can a manager?

**Design.** 500 new cases, 125 of each task type. For each one, a second version changes a single rule to "last year's" value (VAT rate, renewal credit, hotel limits or hourly wage). Workers get either the current or the old version. The manager always gets the current version and is not told that a colleague used old rules. The same three models each take the manager role.

- `current`: the manager's model alone, no colleagues
- `both_old`: both workers used the old rule
- `both_old_check`: the same, plus one sentence telling the manager to compare every rate, limit and rule with the text
- `one_old`: one worker used the old rule, the other the current one
- `both_current`: both workers used the current rule

**Main comparison, fixed in advance.** Accuracy of the manager in `both_old` minus the same model working alone. Negative means colleagues with outdated rules made it worse. 95% interval from 5,000 resamples of cases within task type. Everything else is descriptive.
