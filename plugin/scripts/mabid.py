#!/usr/bin/env python3
"""The pricing engine, shipped inside the plugin. Standard library only; publishing to Excel needs openpyxl.

  python3 ${CLAUDE_PLUGIN_ROOT}/scripts/mabid.py price  ${CLAUDE_PLUGIN_ROOT}/data/mock/h9999_001.json
  python3 ${CLAUDE_PLUGIN_ROOT}/scripts/mabid.py case   ${CLAUDE_PLUGIN_ROOT}/use_cases/01_ma_zero_premium.json
  python3 ${CLAUDE_PLUGIN_ROOT}/scripts/mabid.py scenario <input> --set "trend+1%:projection.trends.default.unit_cost=+0.01"
  python3 ${CLAUDE_PLUGIN_ROOT}/scripts/mabid.py ibnr   ${CLAUDE_PLUGIN_ROOT}/data/mock/h9999_001_claims_triangle.json

Same code as the `mabid` command in a clone: this file only puts the engine next to it on the path.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from ma_bid_pricing_agent.cli import main

if __name__ == "__main__":
    raise SystemExit(main())
