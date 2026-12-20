"""Part D bid: PD BPT Worksheets 1-2 + Summary, simplified."""

from __future__ import annotations

from ..categories import PD_SCRIPT_TYPES
from .credibility import blend, credibility


def price_partd(inp: dict) -> dict:
    pd = inp["part_d"]
    years = inp["projection"]["years"]
    z = credibility(pd["member_months"], **inp.get("credibility", {}))
    lines, allowed = {}, 0.0
    for st in PD_SCRIPT_TYPES:
        b = pd["scripts"].get(st)
        if b is None:
            continue
        t = pd["trends"].get(st, pd["trends"]["default"])
        util = b["scripts_per_1000"] * (1 + t["util"]) ** years
        cost = b["allowed_per_script"] * (1 + t["unit_cost"]) ** years
        exp_pmpm = util * cost / 12_000
        manual = pd["manual_rate"].get(st, exp_pmpm)
        a = blend(exp_pmpm, manual, z)
        lines[st] = {"scripts_per_1000": round(util, 2), "allowed_per_script": round(cost, 2),
                     "allowed_pmpm": round(a, 4)}
        allowed += a
    plan_liability = allowed * (1 - pd["member_cost_share_pct"]) - pd["rebates_pmpm"]
    nbe = pd["non_benefit_pmpm"]
    m = inp["targets"]["partd_margin_pct"]
    bid = (plan_liability + nbe) / (1 - m)
    return {
        "credibility": round(z, 4),
        "script_types": lines,
        "allowed_pmpm": round(allowed, 4),
        "plan_liability_pmpm": round(plan_liability, 4),
        "non_benefit_pmpm": nbe,
        "gain_loss_margin_pct": m,
        "standardized_bid_pmpm": round(bid, 4),
    }
