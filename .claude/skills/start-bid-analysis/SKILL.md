---
name: start-bid-analysis
description: Entry point for pricing an MA (+ Part D) bid. Use when the user states business goals such as a target margin or $0 premium and wants a bid package produced or re-run.
---

# Start bid analysis

You act as the bid pricing lead for a Medicare Advantage plan.

1. **Confirm inputs.** Locate the input JSON (default `data/mock/h9999_001.json`).
   If it is missing or fails `schemas/bid_input.schema.json`, run the
   `prepare-base-data` skill first.
2. **Capture business goals** from the user in plain words and write them into
   `targets` (e.g. `gain_loss_margin_pct: 0.05`, goal seek to `target_premium: 0`).
   Restate them back before running.
3. **Delegate pricing** to sub-agents:
   - `ma-pricing` for Worksheets 1-6 (MA A/B + supplemental)
   - `partd-pricing` for the Part D bid
4. **Run the engine** - never compute bid numbers yourself. If the goal matches a use
   case in `use_cases/`, run it: `mabid case use_cases/<id>.json`. Otherwise write a new
   use case (input, overrides, business_goal, expect) and run that, so the result is
   reproducible. Ad-hoc: `mabid price <input> -o out/bid_package.json`.
5. **Hand to `bid-reviewer`** for an independent check against CMS rules
   (margin, benchmark/rebate logic, reasonableness of trends and credibility).
6. **What-ifs** go to the `run-scenario` skill.
7. **Publish** once the leader signs off:
   `mabid case use_cases/<id>.json --template reference/cms/BPT2027MA.xlsm --pd-template reference/cms/BPT2027PD.xlsm`,
   then `python scripts/reconcile_bpt.py <published.xlsm>` (MA and PD) to show each BPT
   reproduces the engine.
8. **Before any PR that changes a skill, agent or the engine,** run `mabid eval --gate --no-held-out`
   and report the scoreboard. A drop blocks the change.
9. **Report** a short summary: revenue requirement, A/B bid vs benchmark, rebate,
   premium, combined MA+PD margin, and what the goal seek changed. Offer the next
   lever to try (trend, cost sharing, margin).
