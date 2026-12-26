---
name: run-scenario
description: Answer "what if" questions about the bid - higher trend, lower risk scores, different margin, richer or leaner benefits, benchmark changes. Use when a business leader asks how a change would affect premium, benefits or margin.
---

# Run scenario

1. **Translate the question into assumption changes** and say them back in one line each.
   Common levers (paths in the input JSON):
   | Business question | Override |
   |---|---|
   | "Trend is a point higher" (means unit cost, all medical) | `projection.trends.default.unit_cost=+0.01`, `projection.trends.a.unit_cost=+0.01`, `projection.trends.j.unit_cost=+0.01` |
   | A different Part D margin | `targets.partd_margin_pct=0.05` |
   | (inpatient `a` and Part B drugs `j` have their own trends: "all medical costs" moves all three) | `projection.trends.a.unit_cost=+0.01`, `projection.trends.j.unit_cost=+0.01` |
   | Members use more services | `projection.trends.default.util=+0.01` |
   | Risk scores come in lower | `projection.risk_score=<new>` |
   | Accept a thinner margin | `targets.gain_loss_margin_pct=0.03` |
   | Keep today's benefits (no goal seek) | `targets.goal_seek.lever=none` |
   | CMS benchmark changes | `benchmark.standardized_pmpm=+15` |
   | Star rating changes | `benchmark.star_rating=4.5` |
2. **Run the engine**, never estimate:
   `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/mabid.py scenario ${CLAUDE_PLUGIN_ROOT}/data/mock/h9999_001.json --set "<name>:<path>=<value>" ...`
   (Several `--set` with the same name combine into one scenario.)
3. **Explain the result as an actuary would.** With goal seek on, premium stays at the
   target, so shocks show up as changes in member cost sharing (benefit richness).
   Name the trade-off: margin vs. benefits vs. premium.
   **A trend or cost question has two answers; give both.** *Known before filing*: the command
   above re-prices and members pay through leaner benefits. *Happens after filing*: add `--locked`
   to the same command; the bid and benefits stay and the margin takes the hit.
4. Suggest the next scenario worth running, if one is obvious.
