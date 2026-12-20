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
- **Never let a library re-save a CMS template.** Write cells with `xlsx_patch.write_cells`
  so macros and validations survive.
- **Excel is an output format, not the workspace.** Pipeline: use case -> input JSON ->
  `schemas/bid_package.schema.json` -> `mabid publish` into the BPT .xlsm (input cells only).
- **Golden results are the contract.** A changed number in `tests/golden/` is a changed bid;
  call it out in the PR.

## Commands
- `pip install -e ".[dev]"` then `ruff check . && pytest`
- `mabid price data/mock/h9999_001.json -o out/bid_package.json`
- `mabid ibnr data/mock/h9999_001_claims_triangle.json`
- `mabid scenario data/mock/h9999_001.json --set "name:path=+value"`
- `mabid case use_cases/*.json --template reference/cms/BPT2027MA.xlsm --pd-template reference/cms/BPT2027PD.xlsm` (end to end)
- After an intended change to numbers: `python scripts/update_golden.py`, review the diff
- Check the BPT reproduces the engine (LibreOffice): `python scripts/reconcile_bpt.py <published.xlsm>`
- Regenerate mock data: `python scripts/make_mock_data.py`

## Workflow
Milestone -> issue -> branch -> PR (`Closes #N`) -> CI green -> squash merge -> release.
`main` is protected; never push to it directly.
