# .claude/ - platform skills (how AI works on this repo)

Skills here are read automatically by Claude Code whenever it works in this repo: in your
editor, or in CI through the Claude Code GitHub Action. They are **never shipped** to users.

| Skill | Used by |
|---|---|
| `pr-review` | a developer asking for a review; the AI review workflow |

The product (bid pricing skills and agents) lives in `../plugin/`. `.github/` decides when
either one runs: workflows decide *when*, skills decide *how*.
