# ma-bid-pricing-agent

Agentic Medicare Advantage + Part D **bid pricing** — a portfolio MVP showing how the
annual CMS bid (traditionally Excel macros + SAS across several teams) can be run by
one person with Claude Code skills, sub-agents and a small deterministic engine.

> All data in this repo is **synthetic**. CMS templates are public but kept out of git.

## The idea
1. **CMS BPT is the source of truth.** Every output key maps to a Bid Pricing Tool worksheet.
2. **Decouple data from Excel.** The actuarial process produces a JSON *bid package*;
   Excel is just the final publishing format.
3. **Agents decide, tools compute.** Agents set assumptions and goals in plain language;
   the `mabid` engine does the math, so runs are reproducible and auditable.

## Quick start
```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
mabid price data/mock/h9999_001.json -o out/bid_package.json
```
In Claude Code: *"Price H9999-001 at a 5% margin and $0 premium"* → `start-bid-analysis` skill.

### What if?
```bash
mabid scenario data/mock/h9999_001.json \
  --set "trend+1%:projection.trends.default.unit_cost=+0.01" \
  --set "margin 3%:targets.gain_loss_margin_pct=0.03"
```
Or just ask: *"What happens if medical trend is a point higher?"* → `run-scenario` skill.
With the $0-premium goal seek on, every shock shows up as a benefit change, which is the
real trade-off a bid team argues about.

### How complete is the base data?
```bash
mabid ibnr data/mock/h9999_001_claims_triangle.json
```
Chain ladder on a paid-claims triangle gives the completion factor the BPT asks for:
claims already incurred in the base year but not yet paid (IBNR) are added back before projecting.

## Layout
| Path | What |
|---|---|
| `.claude/skills/` | Entry points: `start-bid-analysis`, `prepare-base-data`, `run-scenario` |
| `.claude/agents/` | `ma-pricing`, `partd-pricing`, `bid-reviewer` |
| `src/ma_bid_pricing_agent/engine/` | IBNR, projection, credibility, goal seek, scenarios, MA & Part D pricing |
| `schemas/` | Input and bid-package JSON contracts |
| `data/mock/` | Synthetic plan H9999-001 |
| `docs/architecture.md` | Pipeline ↔ CMS worksheet map, roadmap |

## Where this can grow
This repo deliberately builds only the **actuarial skeleton**. Each extension below plugs into
a named step, so the skeleton never has to be rebuilt:

| Extension | Plugs into |
|---|---|
| **Real operational data**: claims, eligibility and provider feeds summarized into the baseline input (the large data-engineering effort in a real carrier) | `prepare-base-data` → `schemas/bid_input.schema.json` |
| **Risk adjustment & coding intensity**: member-level risk scores, CMS normalization and the coding-intensity reduction | `projection.risk_score` → WS5 benchmark |
| **Dual-eligible split**: separate non-DE# and DE# pricing, as the BPT requires | WS2/WS4 columns |
| **Benefit-level pricing**: price each PBP benefit (copays, deductibles, OOP max) instead of one cost-share % | WS3 cost sharing |
| **Rebate reallocation rules**: CMS rounding and allocation order across A/B, Part B and Part D buydowns | WS6 |
| **Part D depth**: defined standard benefit phases, reinsurance, risk corridors, LIS | `engine/partd_bid.py` |
| **Portfolio bidding**: price many plans together and optimize margin across the portfolio | `pipeline.run` over many inputs |
| **Publish to Excel**: write the bid package into the official BPT `.xlsm` and run its validation report | `schemas/bid_package.schema.json` → BPT |
| **Second-model check**: reconcile against an independent industry pricing model | `bid-reviewer` agent |

## CI/CD
Milestone → issue → branch → PR → CI (ruff + pytest) → squash merge → release. `main` is protected.
