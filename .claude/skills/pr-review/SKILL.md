---
name: pr-review
description: Review a pull request in this repo before a human merges it. Use when asked to review a PR or a diff, locally or from CI.
---

# PR review (platform skill - never shipped in the plugin)

Review the diff against this repo's house rules (CLAUDE.md). Be brief and specific.

Check, in order:
1. **Scoreboard.** Does the change touch `plugin/`, `src/` or `evals/`? Then `mabid eval --gate --no-held-out`
   must pass, and new behaviour needs new or updated eval cases in `evals/cases.yaml`.
   Flag any edit to held-out cases made while iterating on a skill.
2. **Agents decide, tools compute.** No bid number typed by a model; every number comes from `mabid`.
3. **Golden results.** A changed file in `tests/golden/` is a changed bid: is it called out in the PR?
4. **Layout.** Product skills/agents only in `plugin/`; platform skills only in `.claude/`; personas only in
   `evals/` or `ops/`. Nothing from `.claude/`, `evals/` or `ops/` may end up in the plugin.
5. **Synthetic data only.** No real carrier, member or claims data; no company names.
6. **One issue = one PR.** The PR says `Closes #N` and serves a hypothesis.

Reply in exactly these sections:
### Summary
### Risks (cite file and line; "None found" if none)
### Scoreboard and tests
### Verdict (one line: looks good / needs changes, and why)

Advisory only. A human merges.
