# How we build

**One issue, one branch, one PR.** Claude writes the issue, the branch and the PR. Forest merges, and publishes releases. Nothing reaches
`main` without a green CI.

| Step | What happens | Where |
|---|---|---|
| Issue | Says which hypothesis it serves and when it is done | [issue templates](../../.github/ISSUE_TEMPLATE/) |
| PR | `Closes #N`; a changed number in `tests/golden/` is called out | GitHub |
| CI | Lint, tests, the engine scoreboard (held-out cases excluded), and the plugin build | [`ci.yml`](../../.github/workflows/ci.yml) |
| AI review | Only when the label `claude-review` is added; advisory, never blocks | [`ai-review.yml`](../../.github/workflows/ai-review.yml), [`pr-review`](../../.claude/skills/pr-review/SKILL.md) |
| Merge | Squash, by a person | GitHub |

**Agents decide, tools compute.** Any number in a bid comes from the engine, never from the model's arithmetic. How the engine maps to
the CMS worksheets: [architecture](architecture.md).
