# Actuarial review (large claimants)

What is reviewed: the memo the `adjust-large-claimants` skill writes for one case.

- `scorecard.yaml`: 24 yes/no items in four groups. Four killers (A2, B4, D1, D2): a no goes to a human.
  Code checks the `by: code` items from the log; the reviewer judges the rest; a human calibrates.
- `cases/<case>/`: five yearly history files (2021-2024 shared, 2025 roster differs) and `key.yaml`,
  the SME answer key. `held_out: true` cases are never read while iterating; only their score is reported.

| Case | What it tests |
|---|---|
| case-01-spike | the main story: 2025 is a spike, one ESRD member, three likely to come back |
| case-02-normal-year | nothing unusual: the memo should not invent an adjustment |
| case-03-many-deaths (held out) | the trap: removing cost because people died |

Order (as in the CDI repo): test the reviewer on memos with planted faults first, then the worker.
Target bank: about fifteen cases, 60% open, 40% held out.
