# Medicare Advantage Bid Pricing

*A portfolio reference implementation, informed by hands-on experience with Medicare Advantage bid workflows. Built independently from scratch with public CMS sources and synthetic data. It contains no employer or client data, code, or confidential information.*

**AI makes the actuarial call and writes down why. Code does the arithmetic. A second AI marks the work, and a person has the last word.**

## The business problem

Every year a Medicare Advantage plan files a bid with CMS for each of its plans, all due in early June. Much of the work is arithmetic. The hard part is
judgment: was last year normal, what is the trend, what to do with a few very expensive members. Two good actuaries can answer differently, and the
answer moves the premium.

```mermaid
flowchart LR
  h["5 years of history"] --> w["AI: makes the call, says why"]
  w <--> e["Code: does every calculation"]
  w --> a["Actuary: reviews and decides"]
  a --> g["Business leader: goal seek on premium and benefits"]
  g --> b["Bid in the CMS workbooks"]
```

**The example.** A fictional plan's inpatient cost for 2025 is 286.94 per member per month, and the year lost money. A few members cost a great deal:
one of them will move to dialysis coverage and should leave the base, and the average of past big claims goes back in. The base becomes 268.66. The
arithmetic is easy. Deciding that 2025 was unusual, where to draw the line, and which of those members will cost this much again, is not.

| Today | With this |
|---|---|
| The reasoning lives in spreadsheets and heads | A written reason for every call |
| Review depends on who has time | The same 24 questions on every memo |
| A "what if" is days of rework | One more engine run |

*Hours saved have not been measured.*

## What the AI simulates: how an actuary arrives at the 2027 data

Not the goal seek. The AI's job comes **before** it: turning five years of history into the 2027 cost that goal seek starts from, the way an actuary
would, and saying why.

```mermaid
flowchart LR
  h["History 2021-2025"] --> t["Trend: how fast cost grows"]
  h --> l["Large claims: is 2025 a fair base?"]
  t --> p["2027 data"]
  l --> p
  p --> g["Goal seek (not part of this loop)"]
```

| Step | The actuary's question | Who does it today |
|---|---|---|
| **Trend** | Does the COVID year, 2021, belong in the average? | Code computes it. The choice was made by us, not yet by the AI ([how](docs/2-build/inpatient-trend.md)) |
| **Large claims** | Was 2025 unusual? Where is the line? Whose cost will come back? | **The worker AI**, marked by the TA AI |
| **2027** | 2025 moved forward two years at the trend | Code. Not yet using the adjusted base |

So the loop below covers **one of the judgments**, large claims, from start to finish. The others can join it the same way.

## The evaluation loop: worker, TA, golden set

A question with no single right answer needs five things.

| Question | Here |
|---|---|
| **1. Whose judgment is the AI imitating?** | A pricing actuary preparing the 2027 data |
| **2. How is it taught?** | A skill that writes down the method: what to look at, what to decide, what to say. Numbers come from the engine |
| **3. Who checks it?** | A separate grader, the teaching assistant. It never sees how the worker thought |
| **4. Against what?** | A golden set: cases with answer keys, and rulings on disputes |
| **5. Who checks the checker?** | Memos with planted faults. The grader must catch them before its marks count |

```mermaid
flowchart TD
  x["Expert: a person with the last word"] -->|writes and rules on| bank["Golden set: cases, keys, rulings"]
  x -->|writes down the method| worker["Worker AI: writes the memo"]
  planted["Memos with planted faults"] -->|test first| ta["TA AI: marks 24 yes/no items"]
  bank --> ta
  worker -->|memo| ta
  ta -->|a killer item fails, or a dispute| x
  x -->|a fix to the method| worker
  x -->|a new ruling or case| bank
```

Think of an essay exam. The **scorecard** is common to every paper, the **answer key** differs per question, and when the assistant and the student
disagree, the **professor's ruling** is final and is written down for next time.

- **Yes or no, never 1 to 5.** Nobody can say why a 3 is not a 4.
- **Code first.** Whether a figure came from the engine needs no AI.
- **Four killer items** send a memo to a person, whatever the total.
- **Some cases are locked.** 6 of 15 are not read while we improve the method; only their score is.
- **Every error found becomes a test.** A hand read found a figure read backwards that the grader had passed. It is now a planted fault.

The design follows the Claude Certified Architect exam guide: explicit criteria (4.1), an independent reviewer instead of self-review (4.6), and
written rules for when a person is needed (5.2). [Scorecard, cases and rulings](evals/actuarial/README.md)

**Who is the expert today?** No actuary has reviewed this. Claude wrote the cases and rulings as a stand-in, and the project owner agreed to the
approach. So the results show that the loop works, not that the judgment is good.

## Two flywheels

| | Inside the team | With the user |
|---|---|---|
| **Who turns it** | The people building the product | The business leader and the bid lead |
| **What runs** | Preparing the data: history, large claims, the 2027 base | The released plugin: goal seek on prepared data |
| **What is judged** | The memo behind the data | What the plugin says and does |
| **What a correction changes** | The method, a ruling or a case | An issue, then the skill that produces the data |
| **Shipped to users** | No | Yes |
| **State** | Turning | Not started |

The skills here **produce data** that other work is built on. An error in the method therefore travels into the bid, which is why it is marked before
anything ships.

## A product loop around the engineering loop

A written [PRD](docs/1-inception/prd.md) says what would make us stop, before the result. Each change is one issue and one PR; a person merges.
[The steps](docs/README.md) · [Decision log](docs/decisions.md)

## Where it stands

| Question | Measured by | Now |
|---|---|---|
| Are the engine's numbers right? | Cases in CI, on every PR | Passing: [scoreboard](evals/scoreboard.md) |
| Does the grader catch faults? | Planted memos, real model (Haiku) | 5 of 5 memos on the second run. The first run found real errors in our own sound memo |
| Does the worker make the call well? | 3 cases, one run each | 24 of 24 each. Too little to call |
| The 15-case bank | Full run | Not yet read |
| Does the plugin hold a good conversation? | Scripted leaders | One QA script run; no scored exam |
| Is it installable? | The release zip in the Claude app | Not yet tried |

## Try it

```bash
pip install -e ".[dev]"
mabid price plugin/data/mock/h9999_001.json -o out/bid_package.json   # engine only, no AI
claude --plugin-dir ./plugin                                          # then: "Price H9999-001 at a 5% margin and $0 premium"
```

## Where things live

| Path | What |
|---|---|
| [`plugin/`](plugin/) | The product: skills, agents and the deterministic engine |
| [`evals/`](evals/) | Engine cases, scoreboard, and the actuarial scorecard, cases and rulings |
| [`ops/`](ops/) | Scripts that run the worker and the grader |
| [`.claude/`](.claude/) | Skills for working on this repo, including the grader. Never shipped |
| [`docs/`](docs/) | The product step by step. [Engine, BPT workbooks and design patterns](docs/2-build/tour.md) |

Part of a family: [supplemental-benefits-scorecard](https://github.com/fmlin0429712024/supplemental-benefits-scorecard) · [clinical-documentation-audit-poc](https://github.com/fmlin0429712024/clinical-documentation-audit-poc) · [ai-product-starter](https://github.com/fmlin0429712024/ai-product-starter)
