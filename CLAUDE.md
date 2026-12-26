# ma-bid-pricing-agent

Portfolio MVP: agentic Medicare Advantage + Part D bid pricing that replaces the
Excel-macro / SAS workflow with Claude Code skills, sub-agents and a small,
deterministic Python engine.

## House rules (same as the scorecard repo)
- **This is a showcase, not a production system.** Simple, demo-able, easy to explain, textbook
  approach kept small. Fewer switches is better; every manual trigger is in `docs/switches.md`.
- **One issue = one PR. The human merges; AI never merges or releases.** Claude writes issues,
  branches, PRs and docs; Forest acts at the gates (`ready`, merge, publish a release).
- **PDLC first.** Every change serves a hypothesis issue. The loop is in `docs/README.md`, the PRD in `docs/1-inception/prd.md`:
  hypothesis -> build (PR + scoreboard) -> release (plugin) -> users -> scoreboard -> decide.
- **The scoreboard is the gate.** A change to a skill, agent or engine must keep
  `mabid eval --gate` green. Add or update eval cases with every feature. Don't peek at
  held-out cases while iterating.
- **Name the pattern.** Cite the CCAR-F task statement or agent pattern behind a design choice.

## Where things live
- `plugin/` = the product: skills, agents, and the engine they call (`plugin/scripts/`), with its data and use cases.
  Shipped exactly as is and runs on its own. Test with `claude --plugin-dir ./plugin`.
- `src/mabid_dev/` = the scoreboard and simulated users (`mabid eval / simulate / decide`). Never shipped.
- `.claude/` = the platform (skills for working on this repo, e.g. `pr-review`). Never shipped.
- `.github/` = when things run (CI, AI review, release). Workflows decide *when*, skills decide *how*.
- `evals/`, `ops/` = test cases and personas. Never shipped.
Rule: a skill lives where the tool that reads it looks.

**Workflows vs skills.** `.github/workflows/` = deterministic orchestration (when, in what order).
Skills = LLM judgment (how), each with a clear input -> output. Scripts are plumbing only; no prompt
text in workflows or scripts. A platform skill arrives together with the workflow that calls it.

## Ground rules
- **Synthetic data only.** Never add real carrier, member or claims data. Repo is public.
- **The CMS BPT is the source of truth.** Templates live in `reference/cms/` (git-ignored;
  download from cms.gov > Bid Forms & Instructions). JSON keys map to BPT worksheets.
- **Agents decide, tools compute.** Any number that ends up in a bid must come from
  `mabid` / `ma_bid_pricing_agent.engine`, never from model arithmetic.
- **Never let a library re-save a CMS template.** Write cells with `xlsx_patch.write_cells`
  so macros and validations survive.
- **Excel is an output format, not the workspace.** Pipeline: use case -> input JSON ->
  `plugin/schemas/bid_package.schema.json` -> `mabid publish` into the BPT .xlsm (input cells only).
- **Golden results are the contract.** A changed number in `tests/golden/` is a changed bid;
  call it out in the PR.

## Commands
- `mabid eval` (scoreboard) · `mabid eval --gate --no-held-out` (what CI runs) · `mabid eval --record` (at release)
- `mabid simulate` (simulated users -> `ops/runs.jsonl`) · `mabid decide` (continue / pivot / kill suggestions)
- `python scripts/build_plugin.py` (plugin zip in `dist/`)
- `pip install -e ".[dev]"` then `ruff check . && pytest`
- `mabid price plugin/data/mock/h9999_001.json -o out/bid_package.json`
- `mabid ibnr plugin/data/mock/h9999_001_claims_triangle.json`
- `mabid scenario plugin/data/mock/h9999_001.json --set "name:path=+value"`
- `mabid case plugin/use_cases/*.json --template reference/cms/BPT2027MA.xlsm --pd-template reference/cms/BPT2027PD.xlsm` (end to end)
- After an intended change to numbers: `python scripts/update_golden.py`, review the diff
- Check the BPT reproduces the engine (LibreOffice): `python scripts/reconcile_bpt.py <published.xlsm>`
- Regenerate mock data: `python scripts/make_mock_data.py`

## Workflow
Hypothesis issue -> feature issue -> branch -> PR (`Closes #N`) -> CI + scoreboard green -> human squash-merges -> release (plugin) -> decision log.
`main` is protected; never push to it directly.
