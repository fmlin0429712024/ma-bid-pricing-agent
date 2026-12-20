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

## Layout
| Path | What |
|---|---|
| `.claude/skills/` | Entry points: `start-bid-analysis`, `prepare-base-data` |
| `.claude/agents/` | `ma-pricing`, `partd-pricing`, `bid-reviewer` |
| `src/ma_bid_pricing_agent/engine/` | Projection, credibility, goal seek, MA & Part D pricing |
| `schemas/` | Input and bid-package JSON contracts |
| `data/mock/` | Synthetic plan H9999-001 |
| `docs/architecture.md` | Pipeline ↔ CMS worksheet map, roadmap |

## CI/CD
Milestone → issue → branch → PR → CI (ruff + pytest) → merge → release. `main` is protected.
