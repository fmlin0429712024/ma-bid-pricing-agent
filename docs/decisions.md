# Decision log

One line per round of the PDLC loop: what we measured, and continue / pivot / kill.
Suggestions come from `mabid decide`; the decision is a human's.

| Date | Version | Hypothesis | Evidence | Decision |
|---|---|---|---|---|
| 2026-12-24 | 0.5.0 | H1-trust | Code-graded scoreboard 13/13 (MA 9/9, Part D 4/4, held-out 3/3). CMS templates reproduce the engine (MA $1,018.78 vs $1,018.83 PMPM; Part D to the cent). | **Continue** - trust is good enough to build on. |
| 2026-12-24 | 0.5.0 | H2-value | Simulated users only: 10/10 asks ended in a passing bid. Scripted personas, no LLM in the loop yet. | **Keep testing** - next round puts an LLM-played persona against the real skill. |
| 2026-12-24 | 0.5.0 | H3-adopt | No real users. | **Unvalidated** - needs 2-3 real people before any decision. |
| 2026-12-26 | 0.5.0 | H1, H2 | Review against the CDI method: H1 covers the engine, not the conversation; `simulate` has no AI in it. | **Split H1** into engine and conversation. **Withdraw** the H2 "10 of 10" as evidence. Next: test the grader before the plugin (CCAR-F 4.6). |
| 2026-12-26 | 0.5.0 | H1-conversation | Eric's five lines are fixed and each has a right answer. | **Test, not eval:** an answer table graded by code, run several times on Haiku. **Defer** open-ended Eric (any wording, judged by a model) to a later iteration. |

## Retired
Nothing retired yet. A kill decision above moves the feature here, with its evidence.
