# ma-bid-pricing-agent

*A portfolio reference implementation, informed by hands-on experience with Medicare Advantage bid workflows. Built independently from scratch with public CMS sources and synthetic data. It contains no employer or client data, code, or confidential information.*

Agentic Medicare Advantage + Part D **bid pricing** — a portfolio MVP showing how the
annual CMS bid (traditionally Excel macros + SAS across several teams) can be run by
one person with Claude Code skills, sub-agents and a small deterministic engine.

## The idea
1. **CMS BPT is the source of truth.** Every output key maps to a Bid Pricing Tool worksheet.
2. **Decouple data from Excel.** The actuarial process produces a JSON *bid package*;
   Excel is just the final publishing format.
3. **Agents decide, tools compute.** Agents set assumptions and goals in plain language;
   the `mabid` engine does the math, so runs are reproducible and auditable.

## The PDLC loop
This repo shows a **product** development life cycle on a small agentic product: how an idea
is tested and decided with evidence, in a loop that repeats. SDLC (PRs, CI) is the light engine
inside it. Full picture: [`docs/README.md`](docs/README.md).

```mermaid
flowchart LR
  idea[Idea] --> hyp[Hypothesis issue] --> build[Build: PR + scoreboard] --> rel[Release: plugin]
  rel --> use[Users try it: ops log] --> score[Scoreboard] --> dec{Decide}
  dec -- continue / pivot --> hyp
  dec -- kill --> retire[Retire]
```

| Step | Open this |
|---|---|
| PRD | [`docs/1-inception/prd.md`](docs/1-inception/prd.md) |
| Hypotheses | GitHub issues labelled `hypothesis` · [`docs/1-inception/hypotheses.yaml`](docs/1-inception/hypotheses.yaml) |
| Scoreboard | [`evals/scoreboard.md`](evals/scoreboard.md) · cases in [`evals/cases.yaml`](evals/cases.yaml) (Given / When / Then) |
| Users | [`ops/personas.yaml`](ops/personas.yaml) (**simulated** for now) · run log [`ops/runs.jsonl`](ops/runs.jsonl) |
| Decisions | [`docs/decisions.md`](docs/decisions.md) |
| Release | GitHub Releases: an installable Claude Code plugin |

## Agent design patterns used
Four common multi-agent patterns show up in this one project:

- **Pipeline**: base data → IBNR → projection → pricing → CMS Excel, each step feeding the next.
- **Hub and spoke**: the `start-bid-analysis` skill splits the work, hands it to the `ma-pricing` and `partd-pricing` agents, and assembles one bid.
- **Parallel**: MA and Part D are priced independently, side by side.
- **Generator + critic**: an independent `bid-reviewer` agent re-checks the finished bid, backed by deterministic checks, golden tests and reconciliation with the CMS templates.

## End to end in one command
```bash
mabid case plugin/use_cases/*.json --template reference/cms/BPT2027MA.xlsm \
                            --pd-template reference/cms/BPT2027PD.xlsm
```
```
[PASS] 01_ma_zero_premium: MA: 5% margin, $0 member premium
   ok  ma_bid.worksheet_6_summary.total_ma_premium = 0.0
   ok  goal_seek.iterations = 22
   -> out/01_ma_zero_premium/01_ma_zero_premium_BPT2027MA.xlsm (166 cells)
[PASS] 02_ma_trend_shock: MA: same goals, medical trend one point higher
[PASS] 03_partd_drug_classes: Part D: bid built from drug classes at a 4% margin
   -> out/03_partd_drug_classes/03_partd_drug_classes_BPT2027PD.xlsm (62 cells)
[PASS] 04_partd_new_drug: Part D: a new high-cost obesity drug launches
```
Each **use case** (`plugin/use_cases/`) pins an input, a business goal and the results it must hit.
The engine converges, checks the expectations, writes the bid package, and fills the
**official CMS MA and Part D Bid Pricing Tools** (input cells only, per the cell maps in
`plugin/schemas/`; the publisher refuses locked or formula cells and patches the cells' XML in place,
so macros, dropdown validations and formatting stay byte-identical). Recalculated with the
templates' own formulas, the BPTs reproduce the engine (`scripts/reconcile_bpt.py`):

| Template | Engine | CMS template |
|---|---:|---:|
| MA, projected allowed PMPM | $1,018.83 | $1,018.78 |
| Part D, allowed PMPM (use case 04) | $309.26 | $309.26 |

Golden results in `tests/golden/` lock every number in CI: same inputs, same bid, every time.

## Quick start
```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
mabid price plugin/data/mock/h9999_001.json -o out/bid_package.json
```
In Claude Code: `claude --plugin-dir ./plugin`, then *"Price H9999-001 at a 5% margin and $0 premium"* → `start-bid-analysis` skill.

### What if?
```bash
mabid scenario plugin/data/mock/h9999_001.json \
  --set "trend+1%:projection.trends.default.unit_cost=+0.01" \
  --set "margin 3%:targets.gain_loss_margin_pct=0.03"
```
Or just ask: *"What happens if medical trend is a point higher?"* → `run-scenario` skill.
With the $0-premium goal seek on, every shock shows up as a benefit change, which is the
real trade-off a bid team argues about.

### Part D from drug classes
Part D is priced from therapeutic classes (diabetes incl. GLP-1s, cancer, blood pressure,
cholesterol, blood thinners, inhalers, immunology...), each with its own utilization, cost
and trend, then rolled up into the BPT script types. In the synthetic plan, GLP-1s are the
single largest Part D cost and grow ~15% a year; generic blood-pressure drugs barely register.
Use case 04 launches a new brand obesity drug: at the same 4% margin the Part D bid rises
from $178 to $217 PMPM.

### How complete is the base data?
```bash
mabid ibnr plugin/data/mock/h9999_001_claims_triangle.json
```
Chain ladder on a paid-claims triangle gives the completion factor the BPT asks for:
claims already incurred in the base year but not yet paid (IBNR) are added back before projecting.

## Layout
| Path | What |
|---|---|
| `plugin/use_cases/` | Deterministic business scenarios with expected results |
| `plugin/` | **The product.** Skills `start-bid-analysis`, `prepare-base-data`, `run-scenario`; agents `ma-pricing`, `partd-pricing`, `bid-reviewer`. Shipped as a plugin |
| `.claude/` | **The platform.** Skills for working on this repo (`pr-review`). Never shipped |
| `.github/` | When things run: CI, AI review, release |
| `plugin/scripts/ma_bid_pricing_agent/engine/` | IBNR, projection, credibility, goal seek, scenarios, MA & Part D (drug classes) |
| `plugin/scripts/ma_bid_pricing_agent/publish.py` | Writes the bid into the CMS MA and PD BPT `.xlsm` (`xlsx_patch.py` keeps the file intact) |
| `plugin/schemas/` | Input and bid-package JSON contracts; BPT cell map |
| `plugin/data/mock/` | Synthetic plan H9999-001 |
| `docs/2-build/architecture.md` | Pipeline ↔ CMS worksheet map, roadmap |

## Where this can grow
This repo deliberately builds only the **actuarial skeleton**. Each extension below plugs into
a named step, so the skeleton never has to be rebuilt:

| Extension | Plugs into |
|---|---|
| **Real operational data**: claims, eligibility and provider feeds summarized into the baseline input (the large data-engineering effort in a real carrier) | `prepare-base-data` → `plugin/schemas/bid_input.schema.json` |
| **Risk adjustment & coding intensity**: member-level risk scores, CMS normalization and the coding-intensity reduction | `projection.risk_score` → WS5 benchmark |
| **Open-ended conversation**: business leaders ask anything; agents translate it into new use cases | `run-scenario` → `plugin/use_cases/` |
| **Dual-eligible split**: separate non-DE# and DE# pricing, as the BPT requires | WS2/WS4 columns |
| **Benefit-level pricing**: price each PBP benefit (copays, deductibles, OOP max) instead of one cost-share % | WS3 cost sharing |
| **Rebate reallocation rules**: CMS rounding and allocation order across A/B, Part B and Part D buydowns | WS6 |
| **Part D depth**: defined standard benefit phases, reinsurance, risk corridors, LIS, negotiated-price drugs | `engine/partd_bid.py`, `engine/partd_classes.py` |
| **Portfolio bidding**: price many plans together and optimize margin across the portfolio | `pipeline.run` over many inputs |
| **Fuller Excel publishing**: today MA header/WS1/WS2/WS4 and the PD projection; next MA WS3 cost sharing, WS5 county detail, PD base financials, and the templates' validation reports | `plugin/schemas/bpt_*_cell_map.json` |
| **Second-model check**: reconcile against an independent industry pricing model | `bid-reviewer` agent |

## CI/CD
Milestone → issue → branch → PR → CI (ruff + pytest) → squash merge → release. `main` is protected.
