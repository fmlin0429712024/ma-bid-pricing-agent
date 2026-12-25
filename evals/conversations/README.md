# Conversation evals (layer 2b): a persona talks to the plugin

| File | What it is |
|---|---|
| `eric.yaml` | **The gold standard.** Use-case card (who Eric is, goals, worries) + must/should checklist |
| `eric-01-ai-played.md` | A recorded conversation: the thing that gets graded, not the answer |
| `eric-01-grade.md` | That conversation graded against the checklist, with a column for human calibration |

Loop: write the card -> run the conversation (by hand now; later headless `claude -p`, then CI)
-> grade against the checklist -> a human ticks the same list -> the reviewer is trusted only as
far as it agrees with the human. New misses go on the reviewer's checklist first, and onto the
worker's skill once they keep showing up.
