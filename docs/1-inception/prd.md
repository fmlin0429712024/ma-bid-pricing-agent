# PRD: Medicare Advantage bid pricing

Five parts: one story, then numbers.

*This is a demo. The domain is real, the plan and its data are fictional, and the assumptions are textbook settings: a real pricing
team would use its own. The lines and gates are examples. What carries over to any domain is the method. Where it is heading: the
[vision](vision.md).*

| | Part | The number that matters |
|---|---|---|
| 1 | The story | - |
| 2 | The hypotheses | Engine: 90% or more. Conversation and value: no evidence yet |
| 3 | The proof | 13 engine cases now; a transcript exam and persona conversations next |
| 4 | Going live | Every number in a reply traces to the engine, before anyone outside the team uses it |
| 5 | The risks | One early signal for each |

## The case
An insurer files **one bid per plan per year**, and a plan is one product for one area (say, an HMO for a few counties). A large
insurer has several areas in each state, several plan types in each area and several benefit levels of each, so it files hundreds of
bids, all due on the first Monday of June for the following year. Each bid is complete on its own: inpatient, physician, dental,
vision, drugs.

**This proof of concept takes one:** a fictional HMO (H9999-001) imagined in the Greater Chicago area of Illinois, contract year
2027, and inside it one question: how large claims among members with diabetes change the inpatient cost. The place is a label for
the story. No figure here is an Illinois price; CMS sets real benchmarks county by county, and this demo uses one made-up number.

## 1. The story
Every year a Medicare Advantage plan files a bid with CMS in the official Bid Pricing Tools, two Excel workbooks (MA and Part D). The
work is spread over Excel macros, SAS jobs and several teams. A business leader asks "can we do $0 premium at 5% margin?", and each
answer is days of rework. Each "what if" after that is another round.

**So the leader states the goal, an agent turns it into assumptions, and a deterministic engine does the actuarial math.** The result is
written into the official workbooks, whose own formulas reproduce the engine's numbers. The bid lead reviews and signs off. The AI never
sets a number by its own arithmetic, and never files a bid.

**Why it is worth doing**
- **A goal becomes a bid in minutes, not days,** and every what-if is one more run, not another round.
- **The same method every time:** IBNR completion, trend, credibility, goal seek, whoever is on the team this year.
- **Every number has an owner:** an engine run or an assumption someone set, never the model's arithmetic.

**First round:** one plan (H9999-001), MA and Part D, four use cases, and one business leader, Eric.

### How big is the work
Rounded public figures, to give a frame; this demo takes one slice of each.

| | In the real world | In this demo |
|---|---|---|
| Bids | One per plan per year. 3,373 individual MA plans for 2026, not counting special needs plans ([KFF](https://www.kff.org/medicare/medicare-advantage-2026-spotlight-a-first-look-at-plan-offerings/)) | 1 plan |
| Conditions | 115 payment condition categories in CMS's risk model (V28) ([list](https://icdlist.com/icd-10/hcc)). The bid is not priced disease by disease | Diabetes |
| Cost lines | The MA bid prices by service category (inpatient, physician, ...), Part D by drugs grouped in classes or tiers | Inpatient |
| Judgments | A handful per bid: is the base year normal, the trend, large claims, benefits, margin | Large claims |

### Why AI, and what it is not
The arithmetic is code and needs no AI. AI is used where two good actuaries could write different things: reading this plan's
history and claimant stories, making the call, and saying why.

The case for it is **the same method on every plan, a written reason for every call, and a second look at every memo** instead of a
sample. It is not a headcount story like reviewing thousands of clinical records a day: the volume here is one or two orders of
magnitude smaller, and hours saved have not been measured.

## 2. The hypotheses

| | Pass | Kill | Why this line | Now |
|---|---|---|---|---|
| **H1-engine. Are the numbers right?** Code-graded pass rate, lowest segment | 90% or more | 70% or less | A bid that is wrong one time in ten can't be filed | 13 of 13, and both CMS workbooks agree: continue |
| **H1-conversation. Can we trust the marks?** Planted faults the reviewer catches | 90% or more | 70% or less | If the grader misses faults, no conversation score means anything | no evidence yet |
| **H2-value. Is it worth having?** Persona conversations that pass their checklist | 80% or more | 50% or less | Below half, the leader is better off asking the actuary | no evidence yet |
| **H3-adopt. Do people come back?** Real users with a second session | 50% or more | 20% or less | Needs real people | unvalidated |

**H1 is two questions.** Engine accuracy is proved. Whether the conversation around it is sound is a separate question, and it is open.
**The earlier "10 of 10" for H2 is withdrawn:** `mabid simulate` replays engine cases under persona names with no AI in the loop, so it
is no evidence of value. Lines are set before the result. Data: [`hypotheses.yaml`](hypotheses.yaml).

## 3. The proof
**Compared with what?** With today. A real project measures two things by hand before switching anything on:
- **Hours from a leader's goal to a priced bid.** Without it, "it saves time" is an opinion.
- **How often two pricing actuaries accept the same assumptions.** That is the ceiling for any judgment the agent makes.

**Measured how?** Two layers, and two exams in the second one:

| | Engine | Conversation |
|---|---|---|
| What is judged | The numbers | What the agent says and does around them |
| Who knows the answer | The engine and the CMS workbooks | A use-case card and checklist, written in advance |
| First exam | 13 cases on every PR ([scoreboard](../../evals/scoreboard.md)) | **Test the grader:** finished transcripts, good and flawed on purpose, a third locked |
| Then | - | **Test the plugin:** scripted leaders talk to the real plugin, graded by the checklist |
| How it's graded | Code | Code for every number, two independent reviewers for the rest, a person for disputes |

**The actuarial memo** (large claimants) has its own loop: the worker writes, a separate grader marks 24 yes/no items against a
case key, a person rules on disputes, and rulings go back into the cases ([how](../../evals/actuarial/README.md)). So far: the grader
caught four planted faults, the worker passed three cases on one run each, and a hand read still found an error the grader passed.
Too little to call.

The grader is tested before the plugin: a score from an untested grader means nothing. After release the bid lead's corrections
become new cases: "trend 6%, not 5" is the strongest signal there is.

## 4. Going live

| Stage | Who reads every reply | Gate to enter |
|---|---|---|
| **Exam** (we are here) | - | - |
| Pilot, the pricing team | The bid lead | H1-engine passes, H1-conversation passes on 3 runs, every number in a reply traced to the engine by code |
| Business leaders | The bid lead reads every filed bid | H2-value passes on 3 runs, and the bid lead changes no more than one assumption in five |
| Leaders on their own for what-ifs | Only bids that will be filed | Corrections stay rare for a full bid season |

A filed bid always has a human sign-off, at every stage.

## 5. The risks

| Risk | How we would notice |
|---|---|
| A number the engine never produced | The code check on replies fails |
| Both reviewers miss the same fault | Caught rate on the locked pile drops |
| We tune to our own exam | The practice pile improves, the locked pile doesn't |
| Assumptions look right but aren't | The bid lead changes them, and that becomes a case |
| Leaders stop asking the actuary | Corrections fall to zero while bids still move |

## Go, or stop?
**Continue.** Next: build the transcript exam, then scripted leaders. Every round, with its number, is in the
[decision log](../decisions.md).
