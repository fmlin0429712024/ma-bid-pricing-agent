# Where the inpatient trend comes from (synthetic)

The 2027 bid starts from 2025, the latest full year when the bid is due (June 2026), and moves it two
years forward. How much it moves each year is the trend. This page shows where the inpatient trend comes from.
All data is made up.

## The data, one file a year
`plugin/data/mock/history/inpatient_2021.json` … `inpatient_2025.json`: same layout every year, two groups
(diabetic members, everyone else), member months, admissions per 1,000 a year, cost per admission.
There is no 2026 file: that year is not over when the bid is due.

| Year | Diabetic share | Admits per 1,000 | Cost per admit |
|---|---:|---:|---:|
| 2021 | 27.0% | 193.14 | 13,468.51 |
| 2022 | 28.0% | 219.48 | 13,939.92 |
| 2023 | 28.5% | 220.58 | 14,427.81 |
| 2024 | 29.0% | 221.68 | 14,932.76 |
| 2025 | 30.0% | 222.79 | 15,455.45 |

The story: diabetic members are a growing share; they are admitted about 2.4 times as often and each stay
costs about 1.2 times as much (heart, stroke, kidney, feet, infections). 2021 is a COVID year with fewer admissions.

## Step 1: formula (code, no AI)
Average yearly change between the first and last year used, price and use separately:
`(last / first) ^ (1 / years) - 1`. One formula, no iteration.

## Step 2: one judgment
Keep 2021 or not? Keeping it reads the COVID rebound as growth: use +3.63% a year. Leaving it out:
use +0.50%, price +3.50%. We leave it out; those are the inpatient trends in the bid input.

## Step 3: 2027
`2025 x (1 + trend)^2` → `inpatient_2027_projected.json` (marked projected, not actual):
225.02 admits per 1,000 and 16,556.26 per admission. The bid then runs goal seek on the projected cost.

```
mabid trend plugin/data/mock/history/inpatient_202*.json --from 2022
```

Next (issue #32): large claimants in 2025, the judgment an actuarial reviewer checks.

## Large claimants (2025)
Ten diabetic members cost more than 250,000 each in 2025, each with a one-line story in
`inpatient_2025.json`; earlier years list amounts only. They are already inside the totals above.

```
mabid large-claims plugin/data/mock/history/inpatient_202*.json
```

| Step | PMPM |
|---|---:|
| Actual | 286.94 |
| Dialysis (ESRD) member out of the base | -5.44 |
| Cost above the line out | -18.72 |
| Average excess put back (5 years) | +5.88 |
| Adjusted base | 268.66 |

Excess above the line was 1.55 to 3.87 PMPM in 2021-2024 and 18.72 in 2025: 2025 is a spike, not a new normal.
The calls (where the line is, who needs a word of their own) are made by the `adjust-large-claimants`
skill, which writes a memo. Whether those calls are right is what the actuarial review will check;
the adjusted base is not yet wired into the bid.
