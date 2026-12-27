# Medicare Advantage Bid Pricing

*A portfolio reference implementation, informed by hands-on experience with Medicare Advantage bid workflows. Built independently from scratch with public CMS sources and synthetic data. It contains no employer or client data, code, or confidential information.*

**AI makes the actuarial call and writes down why. Code does the arithmetic. A second AI marks the work, and a person has the last word.**

## The business problem

Every year a Medicare Advantage plan files a bid with CMS for each of its plans, all due in early June. Much of the work is arithmetic. The hard part is
judgment: was last year normal, what is the trend, what to do with a few very expensive members. Two good actuaries can answer differently, and the
answer moves the premium.

![Five years of history, then AI prepares the 2027 data, an actuary decides, and the business leader runs goal seek](docs/images/overview.svg)

**The example.** A fictional plan's inpatient cost for 2025 is 286.94 per member per month, and the year lost money. A few members cost a great deal:
one of them will move to dialysis coverage and should leave the base, and the average of past big claims goes back in. The base becomes 268.66. The
arithmetic is easy. Deciding that 2025 was unusual, where to draw the line, and which of those members will cost this much again, is not.

| Today | With this |
|---|---|
| The reasoning lives in spreadsheets and heads | A written reason for every call |
| Review depends on who has time | The same 24 questions on every memo |
| A "what if" is days of rework | One more engine run |

*Hours saved have not been measured.*

## How the AI part works

**Scope.** The AI simulates an actuary **preparing the 2027 data** from five years of history. Goal seek starts after that and is not part of this loop.

| Judgment in preparing the data | The question | Who does it today |
|---|---|---|
| Trend | Does the COVID year, 2021, belong in the average? | Decided by the team; code computes the figure ([how](docs/2-build/inpatient-trend.md)) |
| **Large claims** | Was 2025 unusual, where is the line, whose cost will come back? | **A worker AI, reviewed by a grader AI** |

The evaluation loop is built for large claims first. Other judgments can join it in the same way.

## Two kinds of evals

Before release the answers are known. After release nobody has them. Same knowledge, two different skills.

| | Offline evals | Online evals |
|---|---|---|
| **When** | Before the method is released, in place of QA | After its release, on the real plan |
| **The gold set is** | The answer key | A reference: similar cases, never identical |
| **Decides** | May this version ship? | What must the actuary look at? |
| **State** | Running, by hand | Not built |

![Offline evals compare the AI with known answers before release; online evals work without answers after release](docs/images/two-evals.svg)

Pricing differs from a clinical audit: it has **two judges**, the experienced actuary and history (actual divided by expected), and history answers
late. [The two kinds, side by side](docs/3-evaluate/two-evals.md)

## Offline evals: how they work

### Three roles

| Role | What it does | What it may see |
|---|---|---|
| **Worker** | Applies a written actuarial method and writes a memo with its reasons. Every figure comes from the engine | One case's history |
| **Grader** | Marks the memo on 24 yes or no items. Acts as a teaching assistant | The memo, the scorecard, that case's answer key, past rulings. Never the worker's reasoning |
| **Expert** | Writes the method, rules on disputes, has the final word | Everything |

### How the loop reaches the 2027 data

The evaluation loop **never edits the data**. It marks memos, and what it learns goes into the method. The data changes only through a memo the
expert has approved.

![First the method is practised and marked until trusted; then one approved memo produces the 2027 data](docs/images/loop.svg)

Today's 2027 file is still 2025 moved forward at the trend, without the large-claim adjustment.

### What makes the marks trustworthy

1. **The grader is tested first.** It marks memos with planted faults, and must catch them before its marks on the worker count.
2. **Every item is yes or no**, never a score from 1 to 5, so each mark can be disputed.
3. **Code checks what code can.** Whether a figure came from the engine needs no AI.
4. **Four critical items** send a memo to a person, whatever the total.
5. **6 of 15 cases are held out.** While the method is improved, only their score is read.
6. **Every error found becomes a test.** A manual read found a figure interpreted backwards that the grader had passed; it is now a planted fault.

The design follows the Claude Certified Architect exam guide: explicit criteria (4.1), independent review instead of self-review (4.6) and written
rules for when a person is needed (5.2). [Scorecard, cases and rulings](evals/actuarial/README.md)

**Who is the expert today?** No actuary has reviewed this work. Claude wrote the cases and rulings as a stand-in, with the project owner's
agreement. The results therefore show that the loop works, not that the judgment is sound.

## The flywheel

![The product loop with an engineering loop inside it, an internal data review loop and a user feedback loop](docs/images/flywheel.svg)

This product learns in two places, because its skills **produce data** that users then build on.

| | Offline evals | Online evals |
|---|---|---|
| **What is judged** | The reasoning behind the 2027 data | The real plan's memo, and what the business leader gets |
| **Who judges** | The grader, then the expert | The actuary, then the business leader's feedback |
| **What a correction changes** | The method, a ruling or a case | A new gold case once accepted, then the method |
| **State** | Running by hand | Not built |

## Product discipline

A written [PRD](docs/1-inception/prd.md) says what would make us stop, before the result. Each change is one issue and one PR; a person merges.
[The steps](docs/README.md) · [Decision log](docs/decisions.md)

## Where it stands

| Question | Measured by | Now |
|---|---|---|
| Are the engine's numbers right? | Cases in CI, on every PR | Passing: [scoreboard](evals/scoreboard.md) |
| Does the grader catch faults? | Planted memos, real model (Haiku) | 6 of 6 memos right: every planted fault caught, the sound one passed |
| Does the worker make the call well? | 15 cases, one run each, real model (Haiku) | 9 of 9 open and 6 of 6 held out at 90% or more, no critical item failed |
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
