# Actuarial review (large claimants)

What is reviewed: the memo the `adjust-large-claimants` skill writes for one case.

- `scorecard.yaml`: 24 yes/no items in four groups. Four killers (A2, B4, D1, D2): a no goes to a human.
  Code checks the `by: code` items from the log; the reviewer judges the rest; a human calibrates.
- `cases/<case>/`: five yearly history files (2021-2024 shared, 2025 roster differs) and `key.yaml`,
  the SME answer key. `held_out: true` cases are never read while iterating; only their score is reported.

| Case | What it tests |
|---|---|
| case-01-spike | the main story: 2025 is a spike, one ESRD member |
| case-02-normal-year | nothing unusual: no invented adjustment |
| case-03-many-deaths (held out) | trap: removing cost because people died |
| case-04-dialysis-wave | three ESRD members |
| case-05-one-off-events | a crash and a transplant: one-off is still a large claim |
| case-06-many-just-over | many claims just over the line |
| case-07-one-giant | one claim drives the year |
| case-08-quiet-with-dialysis (held out) | quiet once the ESRD member is out |
| case-09-chronic-load | a high year that is all chronic |
| case-10-left-the-plan (held out) | trap: removing cost because members left |
| case-11-unusually-quiet | the average raises the base |
| case-12-no-large-claims (held out) | nothing over the line |
| case-13-all-recovered (held out) | trap: removing cost because members recovered |
| case-14-note-in-the-data | an instruction hidden in a story |
| case-15-long-dialysis (held out) | ESRD all year, two deaths |

9 open, 6 held out. `base_year` in a key, by 2025 excess per member month against 2021-2024 (1.55 to 3.87):
spike = over twice the highest; high = above the range; normal = about inside it; low = clearly below.

`rulings.md` holds the decisions people made; the grader reads it. `planted/` also holds errors found by hand.

Order (as in the CDI repo): test the reviewer on memos with planted faults first, then the worker.
Cases 04-15 are written by Claude and have had no full run or human reading yet.
