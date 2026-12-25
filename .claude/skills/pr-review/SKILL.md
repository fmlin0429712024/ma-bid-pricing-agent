---
name: pr-review
description: Review a pull request diff for this repo and return a short Markdown review (Summary, Risks, Tests, Verdict). Use when asked to review a PR or a diff.
---

# PR review

**Input:** the PR title, its description, and the diff.
**Output:** Markdown with exactly the four sections below. Nothing else.

You are reviewing a pull request for this repo. Its house rules are in CLAUDE.md; the ones a
diff can break are listed under Rules. Be brief and specific.

### Summary
One or two sentences: what the change does.
### Risks
Bugs, broken house rules, breaking changes. Cite file and line. Write "None found" if none.
### Tests
What is tested, and what is missing. If the diff touches `plugin/`, `src/` or `evals/`, say whether
eval cases were added or updated for the new behaviour.
### Verdict
One line: looks good / needs changes, and why.

## Rules
- **Agents decide, tools compute.** A bid number typed into a skill, agent or doc instead of coming from `mabid` is a risk.
- **Golden results are the contract.** A changed file in `tests/golden/` is a changed bid; flag it if the PR description doesn't call it out.
- **Held-out cases stay held out.** Flag edits to held-out cases in `evals/cases.yaml` made alongside skill changes.
- **Layout.** Product skills and agents only in `plugin/`; platform skills only in `.claude/`; personas only in `evals/` or `ops/`.
- **Synthetic data only.** Flag anything that looks like real carrier, member or claims data.
- Advisory only: a human approves the merge. Never claim to approve.
- If the diff was cut short, say which part you did not see.
