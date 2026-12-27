# Two kinds of evals

**The difference is whether anyone knows the answer.** They share one body of knowledge and are two different skills, each with its own
instructions and examples.

![Offline evals compare the AI with known answers before release; online evals work without answers after release](../images/two-evals.svg)

| | Offline evals | Online evals |
|---|---|---|
| **When** | Before release, in place of QA | After release, for as long as it is used |
| **Cases** | The gold set | Real plans, with no answer key |
| **What the gold set is for** | The answer key | Reference: similar cases, never an identical one |
| **How it judges** | Compare with the answer | Compare with how similar cases were decided, and look for differences |
| **What it decides** | May this version ship? | What does the actuary need to look at, and what do we fix next? |
| **State** | Running, by hand | Not built |

## What makes pricing different from a clinical audit

**Two judges, not one.** An audit has one source of truth, the expert. A pricing judgment has a second one: what actually happened.

| Judge | What it says | When |
|---|---|---|
| **The experienced actuary** | Whether the call and its reasons are sound | Any time |
| **History** | Whether a forecast came true: actual divided by expected (A/E). 1 is on target; above 1, the forecast was too low | Only once the year has ended |

**The answer for 2027 arrives late**, in 2028. So the offline exam uses a **backtest**: give the method 2021 to 2023, ask for 2025, the same two
year step as the real bid, and compare with 2025 actual. *Planned, not built.*

Read A/E with care:
- It grades the forecast (trend and base), not the wording or the reasoning of a memo.
- One very expensive year can move it away from 1 even when the judgment was reasonable.
- The history here is synthetic and written by us, so a backtest shows that the mechanism works, not that the method forecasts well.

**Fewer cases, each harder.** An auditor faces a stream of logs. A pricing actuary writes few memos, each weighing several things. So the actuary
can read every memo, and online evals start with her. An evaluator AI comes later, and has to pass the offline exam first.

## How online feeds offline

A correction, or a year's A/E review, is written up as a lesson. It does not change the method by itself: the expert accepts it, it joins the gold
set, and the revised method must pass the offline exam without getting worse.
