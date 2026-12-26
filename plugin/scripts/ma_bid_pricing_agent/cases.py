"""Use cases: fixed input + business goal + expected results -> converged bid package.

A use case is the deterministic "script" a business leader would run. It pins the
input and the goal, so the same numbers come out every time and CI can hold them.
"""

from __future__ import annotations

import json
from pathlib import Path

from .engine.scenario import apply_overrides
from .pipeline import run

ROOT = Path(__file__).resolve().parents[2]


def _get(obj, dotted: str):
    for k in dotted.split("."):
        obj = obj[k]
    return obj


def check(pkg: dict, expect: dict) -> list[dict]:
    results = []
    for path, rule in expect.items():
        val = _get(pkg, path)
        ok = True
        if "eq" in rule:
            ok &= abs(val - rule["eq"]) <= rule.get("tol", 1e-9)
        if "min" in rule:
            ok &= val >= rule["min"]
        if "max" in rule:
            ok &= val <= rule["max"]
        results.append({"check": path, "rule": rule, "value": val, "passed": bool(ok)})
    return results


def load(path: str | Path) -> dict:
    case = json.loads(Path(path).read_text())
    case["_path"] = str(path)
    return case


def run_case(case: dict, root: Path = ROOT) -> dict:
    inp = json.loads((root / case["input"]).read_text())
    inp = apply_overrides(inp, case.get("overrides", []))
    pkg = run(inp)
    pkg["use_case"] = {"id": case["id"], "title": case["title"],
                       "business_goal": case["business_goal"]}
    checks = check(pkg, case.get("expect", {}))
    return {"id": case["id"], "passed": all(c["passed"] for c in checks), "checks": checks,
            "package": pkg}
