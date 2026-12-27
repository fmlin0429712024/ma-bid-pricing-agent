# The product, step by step

**Hypothesis, build, learn.** That is the product development life cycle (PDLC) in three beats.

| Beat | What happens | Folders |
|---|---|---|
| **Hypothesis** | Write down what winning and losing look like, before the result | 1 Inception |
| **Build** | Make it, and ship it only when it passes the exam | 2 Build, 3 Evaluate, 4 Deliver |
| **Learn** | Expert corrections become the next exam. Continue, change course, or stop | 5 Operate |

The usual software life cycle (SDLC) asks *is it built right?* and lives inside the second beat. PDLC also asks *is it worth building?*

```mermaid
flowchart LR
  A["1 Inception<br/>problem, pass line, kill line"] --> B["2 Build<br/>issue, PR, CI"]
  B --> C["3 Evaluate<br/>scoreboard"]
  C -- not yet --> B
  C --> D["4 Deliver<br/>versioned plugin"]
  D --> E["5 Operate<br/>bid lead's corrections"]
  E -- "continue or pivot" --> A
  E -- kill --> F["Retire"]
```

| Step | Question | Open this | State |
|---|---|---|---|
| **1. Inception** | Is it worth building, and what would change our mind? | [Vision](1-inception/vision.md), [PRD](1-inception/prd.md) | done |
| **2. Build** | Is each change built right? | [How we build](2-build/how-we-build.md), [architecture](2-build/architecture.md) | done |
| **3. Evaluate** | Is it good enough? | [How scoring works](3-evaluate/scorecard.md), [scoreboard](../evals/scoreboard.md) | engine done; conversation exam next |
| **4. Deliver** | Can someone else install it? | [How we release](4-deliver/release.md) | the zip runs on its own; not yet tried in the Claude app |
| **5. Operate** | What happens on cases we never wrote? | [Feedback after release](5-operate/feedback.md) | not started |

After every round we write one line in the [decision log](decisions.md): continue, pivot or kill, with the number behind it.

**Steps 3 and 5 are [two kinds of evals](3-evaluate/two-evals.md):** offline, where the answers are known, and online, where they are not. What
the expert accepts from online becomes the next offline exam.

## The hypotheses

| | Pass | Kill | Now (0.5.0) |
|---|---|---|---|
| **H1-engine.** Are the numbers right? | 90% or more | 70% or less | 13 of 13: continue |
| **H1-conversation.** Can we trust the marks? | 90% or more | 70% or less | no evidence yet |
| **H2-value.** Is it worth having? | 80% or more | 50% or less | no evidence yet |
| **H3-adopt.** Do people come back? | 50% or more | 20% or less | unvalidated |
