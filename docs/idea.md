# Idea (the baseline)

**Problem.** Every year a Medicare Advantage plan prices its bid in the CMS Bid Pricing Tool.
The usual workflow is Excel macros and SAS spread across several teams: slow to iterate, hard
to check, and every "what if" from a business leader means another round of manual rework.

**Idea.** Put the bid behind Claude Code skills and agents. A business leader states a goal in
plain words; the agent turns it into assumptions; a deterministic engine does the actuarial
math; the result is written into the official CMS workbooks and checked against them.

**Who it is for.** A plan's bid lead or pricing actuary, and the business leader who asks
"what if". Today all users are **simulated** (see `ops/personas.yaml`).

**What would make it worth it.** The hypotheses in `evals/hypotheses.yaml`, each with a
GitHub issue: trust (matches the CMS tool), value (a goal becomes a passing bid in one short
session), adopt (people come back). New features enter the loop the same way: a new idea,
a new hypothesis issue, another round. See `docs/pdlc.md`.
