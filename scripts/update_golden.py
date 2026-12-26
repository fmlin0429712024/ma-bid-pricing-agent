"""Refresh golden results after an intentional change: python scripts/update_golden.py

Review the diff in the PR: every changed number is a changed bid.
"""

import json
from pathlib import Path

from ma_bid_pricing_agent.cases import load, run_case

ROOT = Path(__file__).parents[1]
for path in sorted((ROOT / "plugin/use_cases").glob("*.json")):
    res = run_case(load(path), ROOT / "plugin")
    pkg = res["package"]
    pkg.pop("generated_at"), pkg.pop("engine_version")
    out = ROOT / "tests" / "golden" / path.name
    out.write_text(json.dumps(pkg, indent=1, sort_keys=True) + "\n")
    print(f"{'PASS' if res['passed'] else 'FAIL'} {path.name} -> {out.relative_to(ROOT)}")
