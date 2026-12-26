# ma-bid-pricing plugin (the product)

Everything in this folder ships to users. Nothing else in the repo does.

| Path | What |
|---|---|
| `.claude-plugin/plugin.json` | Plugin manifest (name, version) |
| `skills/` | `start-bid-analysis` (entry), `prepare-base-data`, `run-scenario` |
| `agents/` | `ma-pricing`, `partd-pricing`, `bid-reviewer` |
| `scripts/` | The pricing engine (`mabid.py` + `ma_bid_pricing_agent/`). Standard library only |
| `data/mock/`, `use_cases/`, `schemas/` | Synthetic plan H9999-001, business scenarios, JSON contracts and BPT cell maps |

**Try it while developing:** from the repo root, `claude --plugin-dir ./plugin`, then ask
"Price H9999-001 at a 5% margin and $0 premium". Nothing to install: the skills
run `python3 ${CLAUDE_PLUGIN_ROOT}/scripts/mabid.py`. Publishing into the CMS BPT needs `pip install openpyxl`.

**Install a release:** download `ma-bid-pricing-<version>.zip` from GitHub Releases and add it
as a plugin in Claude Code or Cowork.

Platform skills (code review, issue drafting) live in `../.claude/` and are never shipped.
Test personas live in `../evals/` and `../ops/` and are never shipped either.
