# How scoring works

Two layers. The first is done; the second is the work ahead.

## Layer 1: the engine (code-graded, every PR)
[`evals/cases.yaml`](../../evals/cases.yaml) holds 13 cases, written Given / When / Then: given an input, when a leader asks for a
change, then the bid moves the right way (higher, lower, same) or lands on a number. Segmented MA and Part D. Three are held out and run
only at release, so nobody tunes to them. CI fails if any segment drops below [`baseline.json`](../../evals/baseline.json).
Results: [scoreboard](../../evals/scoreboard.md).

## Layer 2: the conversation (graded against a card)
A conversation can't be compared with one right answer. So the answer is a **use-case card**: who the leader is, his goal, what else
worries him. With it goes a **checklist** of small pass/fail items: `must` (critical) and `should` (ordinary). Never a 1-to-5 score:
nobody can say why a 3 is not a 4. First card: [`eric.yaml`](../../evals/conversations/eric.yaml).

**Code first.** Every number in a reply must appear in an engine output. That check needs no AI and catches the worst fault.

**Two exams, in this order:**

| Exam | Question | Material | Answers |
|---|---|---|---|
| A. Test the grader | Can the reviewer tell a sound conversation from a flawed one? | Finished transcripts, half with one planted fault | Marks written in advance, each with a reason. A third locked |
| B. Test the plugin | Does the plugin hold a sound conversation? | Scripted leaders talking to the real plugin | The card's checklist |

A comes first: a score from an untested grader means nothing.

**Graders.** Two reviewers in separate contexts (CCAR-F 4.6); code compares them. A disputed `must` goes to a person (5.2). We count
**missed** (both wrong together) and **escalated** (sent to a person), per item (5.5). At least 3 runs before calling a trend. Mistakes
are studied on the practice pile only; on the locked pile we look at the score, never the cases.

**Open decision:** with five `should` items, "80%" turns on whether an n/a counts. Proposed: a conversation passes with every `must`
and at most one `should` missed.

`evals/judgment.yaml` (1-to-5 rubric) is superseded by this and will be folded into the card format.
