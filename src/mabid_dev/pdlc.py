"""PDLC loop helpers: simulated users (with an ops log) and decision suggestions.

`simulate` plays each persona's scripted asks through the eval cases and appends one
line per run to ops/runs.jsonl: who, what, pass/fail, seconds, cost. `suggest` checks
each hypothesis's metric against its pass / kill lines and proposes continue / pivot /
kill. A human writes the final line in docs/decisions.md.
"""

from __future__ import annotations

import json
import time
from datetime import UTC, datetime
from pathlib import Path

import yaml

from ma_bid_pricing_agent import __version__

from .evals import EVALS, ROOT, load_cases, run_case

OPS_LOG = ROOT / "ops" / "runs.jsonl"


def simulate(log: Path = OPS_LOG) -> dict:
    cases = {c["id"]: c for c in load_cases()}
    personas = yaml.safe_load((ROOT / "ops" / "personas.yaml").read_text())["personas"]
    log.parent.mkdir(parents=True, exist_ok=True)
    runs = []
    with log.open("a") as f:
        for p in personas:
            for case_id in p["asks"]:
                t0 = time.perf_counter()
                res = run_case(cases[case_id])
                line = {"at": datetime.now(UTC).isoformat(timespec="seconds"),
                        "version": __version__, "persona": p["name"], "ask": case_id,
                        "passed": res["passed"], "seconds": round(time.perf_counter() - t0, 3),
                        "cost_usd": 0.0, "simulated": True}
                f.write(json.dumps(line) + "\n")
                runs.append(line)
    ok = sum(r["passed"] for r in runs)
    return {"runs": len(runs), "passed": ok, "rate": round(ok / len(runs), 4) if runs else None,
            "personas": len(personas), "cost_usd": 0.0}


def _verdict(value: float | None, h: dict) -> str:
    if value is None:
        return "no data - keep testing"
    if value >= h["pass"]:
        return "continue"
    if value <= h["kill"]:
        return "kill"
    return "pivot"


def suggest(eval_report: dict, sim: dict | None) -> list[dict]:
    hyps = yaml.safe_load((EVALS / "hypotheses.yaml").read_text())["hypotheses"]
    segs = eval_report["score"]["by_segment"].values()
    trust = min([s["rate"] for s in segs] + [eval_report["score"]["held_out"]["rate"] or 0])
    values = {"H1-trust": trust, "H2-value": sim["rate"] if sim else None, "H3-adopt": None}
    return [{"id": h["id"], "metric": h["metric"], "value": values.get(h["id"]),
             "pass": h["pass"], "kill": h["kill"], "suggestion": _verdict(values.get(h["id"]), h)}
            for h in hyps]
