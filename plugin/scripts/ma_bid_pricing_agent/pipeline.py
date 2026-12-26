"""End-to-end pipeline: input JSON -> bid package JSON (the contract)."""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path

from . import __version__
from .engine.goal_seek import goal_seek
from .engine.ma_bid import price_ma
from .engine.partd_bid import price_partd


def run(inp: dict) -> dict:
    goal = inp["targets"].get("goal_seek")
    seek_log = None
    cs = None
    if goal and goal.get("lever") == "member_cost_share_pct":
        def premium(x: float) -> float:
            return price_ma(inp, cost_share_pct=x)["worksheet_6_summary"]["supplemental_premium"]
        # Premium is monotone in cost share; find lowest cost share that hits target premium.
        hi_prem = premium(goal["min"])
        if hi_prem <= goal["target_premium"]:
            cs, iters = goal["min"], 0
        else:
            cs, iters = goal_seek(lambda x: premium(x) - goal["target_premium"] - 0.005,
                                  0.0, goal["min"], goal["max"], tol=1e-7)
        seek_log = {"lever": goal["lever"], "target_premium": goal["target_premium"],
                    "solution": round(cs, 6), "iterations": iters}

    ma = price_ma(inp, cost_share_pct=cs)
    partd = price_partd(inp) if "part_d" in inp else None
    combined = None
    if partd:
        ma_rev = ma["worksheet_4_revenue_requirement"]["total_revenue_requirement_pmpm"]
        ma_m = ma["worksheet_4_revenue_requirement"]["gain_loss_margin_pmpm"]
        pd_rev = partd["standardized_bid_pmpm"]
        pd_m = pd_rev * partd["gain_loss_margin_pct"]
        combined = {"revenue_pmpm": round(ma_rev + pd_rev, 4),
                    "margin_pmpm": round(ma_m + pd_m, 4),
                    "margin_pct": round((ma_m + pd_m) / (ma_rev + pd_rev), 6),
                    # So nobody has to work out the gap by hand (0 when the MA target is met).
                    "shortfall_vs_ma_target_pmpm": round(max(0.0, inp["targets"]["gain_loss_margin_pct"]
                                                             * (ma_rev + pd_rev) - ma_m - pd_m), 2)}
    return {
        "schema_version": "0.1.0",
        "engine_version": __version__,
        "generated_at": datetime.now(UTC).isoformat(timespec="seconds"),
        "plan": inp["plan"],
        "contract_year": inp["contract_year"],
        "goal_seek": seek_log,
        "ma_bid": ma,
        "part_d_bid": partd,
        "ma_pd_combined_margin": combined,
    }


def run_file(path: str | Path) -> dict:
    return run(json.loads(Path(path).read_text()))
