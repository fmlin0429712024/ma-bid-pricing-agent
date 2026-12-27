# Switches - every manual trigger in one place

With none of them used, the project still tests itself and gates every PR on the scoreboard.

| Want to... | Do this | Where | Costs |
|---|---|---|---|
| Get an AI code review on a PR | add label **`claude-review`** | PR -> Labels | a few cents on Haiku (needs repo secret `ANTHROPIC_API_KEY`). Rules: `.claude/skills/pr-review/SKILL.md` |
| Run the scoreboard, all cases | `mabid eval` | your machine | free |
| Record a release's score | `mabid eval --record` | your machine, before a release | free |
| Run the simulated users | `mabid simulate` (appends to `ops/runs.jsonl`) | your machine | free (scripted) |
| Get continue / pivot / kill suggestions | `mabid decide` | your machine | free |
| Run model-graded cases (`evals/judgment.yaml`) | run each ask through the skill, then the rubric through a separate Claude instance | Claude Code, by hand | cents per case |
| Run a persona conversation (`evals/conversations/`) | play the persona from its card against `claude --plugin-dir ./plugin`, then grade with the checklist | Claude Code, by hand | your subscription |
| Play Eric headless, five turns (Haiku) | `bash ops/run_eric.sh` and check it by code (`MODEL=...`, `RUNS=3`) | your machine; logs in `ops/logs/` | your subscription |
| Test the actuarial grader on five memos with planted faults (Haiku) | `python3 ops/check_memo.py` (`MODEL=...`) | your machine; logs in `ops/logs/` | your subscription |
| Run the actuarial worker on the cases and grade its memos (Haiku) | `python3 ops/run_worker.py` (`MODEL=...`, or name cases) | your machine; logs in `ops/logs/` | your subscription |
| Ship a plugin | publish a GitHub release; Actions builds and attaches the plugin zip | GitHub -> Releases | free |

Automatic, no switch: CI on every PR (lint, tests, scoreboard gate without held-out cases, plugin build).
