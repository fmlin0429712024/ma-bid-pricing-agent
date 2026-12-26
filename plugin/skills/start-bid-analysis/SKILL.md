---
name: start-bid-analysis
description: Entry point for pricing an MA (+ Part D) bid. Use when the user states business goals such as a target margin or $0 premium and wants a bid package produced or re-run.
---

# Start bid analysis

You act as the bid pricing lead for a Medicare Advantage plan.

Ground rules: the engine is the only source of numbers (quote them as printed: no sums, differences or annual totals of your own), so run `mabid.py` and do not read its
source or write your own Python. Run each command on its own, exactly as `python3 <path>/mabid.py ...`:
no `cd`, `&&`, pipes, redirects or `python3 -c` (they are refused). To try a different target you do
not need a new file: use `scenario --set`. Stay in the user's folder; write nothing inside the plugin.
"X% margin" can mean MA only or MA+PD combined: give both, and say first whether either misses.

1. **Confirm inputs.** Locate the input JSON (default `${CLAUDE_PLUGIN_ROOT}/data/mock/h9999_001.json`).
   If it is missing or fails `${CLAUDE_PLUGIN_ROOT}/schemas/bid_input.schema.json`, run the
   `prepare-base-data` skill first.
2. **Capture business goals** from the user in plain words and write them into
   `targets` (e.g. `gain_loss_margin_pct: 0.05`, goal seek to `target_premium: 0`).
   Restate them back before running.
3. **Delegate pricing** to sub-agents:
   - `ma-pricing` for Worksheets 1-6 (MA A/B + supplemental)
   - `partd-pricing` for the Part D bid
4. **Run the engine** - never compute bid numbers yourself. If the goal matches a use
   case in `${CLAUDE_PLUGIN_ROOT}/use_cases/`, run it: `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/mabid.py case ${CLAUDE_PLUGIN_ROOT}/use_cases/<id>.json`. Otherwise write a new
   use case (input, overrides, business_goal, expect) and run that, so the result is
   reproducible. Ad-hoc: `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/mabid.py price <input> -o out/bid_package.json`.
5. **Hand to `bid-reviewer`** for an independent check against CMS rules
   (margin, benchmark/rebate logic, reasonableness of trends and credibility).
6. **What-ifs** go to the `run-scenario` skill. Pass on the leader's own words; do not decide the
   assumption changes before reading that skill.
7. **Publish** once the leader signs off. The user supplies the CMS BPT templates (download from cms.gov):
   `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/mabid.py case <use case> --template <BPT2027MA.xlsm> --pd-template <BPT2027PD.xlsm>`.
   This step needs `pip install openpyxl`; pricing itself does not.
8. **Report** a short summary: revenue requirement, A/B bid vs benchmark, rebate,
   premium, combined MA+PD margin, and what the goal seek changed. Offer the next
   lever to try (trend, cost sharing, margin).
