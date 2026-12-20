# ma-bid-pricing-agent

Portfolio MVP: agentic Medicare Advantage + Part D bid pricing that replaces the
Excel-macro / SAS workflow with Claude Code skills, sub-agents and a small,
deterministic Python engine.

## Ground rules
- **Synthetic data only.** Never add real carrier, member or claims data. Repo is public.
- **The CMS BPT is the source of truth.** Templates live in `reference/cms/` (git-ignored;
  download from cms.gov > Bid Forms & Instructions). JSON keys map to BPT worksheets.
- **Agents decide, tools compute.** Any number that ends up in a bid must come from
  `mabid` / `ma_bid_pricing_agent.engine`, never from model arithmetic.
- **Excel is an output format, not the workspace.** Pipeline: input JSON ->
  `schemas/bid_package.schema.json` -> (Phase 2) publish into BPT .xlsm.

## Commands
- `pip install -e ".[dev]"` then `ruff check . && pytest`
- `mabid price data/mock/h9999_001.json -o out/bid_package.json`
- `mabid ibnr data/mock/h9999_001_claims_triangle.json`
- `mabid scenario data/mock/h9999_001.json --set "name:path=+value"`
- Regenerate mock data: `python scripts/make_mock_data.py`

## Workflow
Milestone -> issue -> branch -> PR (`Closes #N`) -> CI green -> squash merge -> release.
`main` is protected; never push to it directly.
