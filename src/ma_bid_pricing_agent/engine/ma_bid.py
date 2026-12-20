"""MA bid: Worksheets 1-6 of the CMS MA BPT, simplified.

Flow: base experience -> projected (WS1) -> credibility blend (WS2) ->
member cost sharing + induced utilization (WS3) -> revenue requirement (WS4) ->
benchmark comparison, rebate or basic premium (WS5/WS6).
"""

from __future__ import annotations

from ..categories import MA_SERVICE_CATEGORIES, MEDICARE_COVERED
from .credibility import blend, credibility
from .projection import CategoryExperience, project

#: CMS rebate percentage by star rating (42 CFR 422.266).
REBATE_PCT_BY_STARS = {5.0: 0.70, 4.5: 0.70, 4.0: 0.65, 3.5: 0.65}
DEFAULT_REBATE_PCT = 0.50


def rebate_pct(stars: float) -> float:
    return REBATE_PCT_BY_STARS.get(stars, DEFAULT_REBATE_PCT)


def induced_utilization(cost_share_pct: float, base_cost_share_pct: float,
                        elasticity: float = 0.5) -> float:
    """Richer benefits (lower member cost share) -> more utilization.

    Simple linear-elasticity model; 1.0 when cost sharing is unchanged.
    """
    return 1 + elasticity * (base_cost_share_pct - cost_share_pct)


def price_ma(inp: dict, cost_share_pct: float | None = None) -> dict:
    """Price one MA plan. `inp` follows schemas/bid_input.schema.json."""
    base = inp["base_period"]
    proj = inp["projection"]
    plan = inp["plan"]
    years = proj["years"]
    cs = plan["member_cost_share_pct"] if cost_share_pct is None else cost_share_pct
    induced = induced_utilization(cs, plan["member_cost_share_pct"],
                                  proj.get("induced_util_elasticity", 0.5))
    z = credibility(base["member_months"], **inp.get("credibility", {}))

    # Gross up incomplete base-period claims (BPT WS1 completion factor; see engine/ibnr.py).
    cf = base.get("completion_factor", 1.0)

    lines, allowed_tot, covered_net, suppl_net = {}, 0.0, 0.0, 0.0
    for code, name in MA_SERVICE_CATEGORIES.items():
        b = base["categories"].get(code)
        if b is None:
            continue
        t = proj["trends"].get(code, proj["trends"]["default"])
        projected = project(CategoryExperience(b["util_per_1000"] / cf, b["cost_per_unit"]),
                            years, t["util"], t["unit_cost"], util_adjustment=induced)
        manual = inp["manual_rate"]["categories"].get(code, {}).get("pmpm", projected.pmpm)
        allowed = blend(projected.pmpm, manual * induced, z)
        net = allowed * (1 - cs)
        lines[code] = {
            "name": name,
            "experience_pmpm": round(projected.pmpm, 4),
            "manual_pmpm": round(manual * induced, 4),
            "allowed_pmpm": round(allowed, 4),
            "cost_sharing_pmpm": round(allowed - net, 4),
            "net_pmpm": round(net, 4),
        }
        allowed_tot += allowed
        if code in MEDICARE_COVERED:
            covered_net += net
        else:
            suppl_net += net

    net_medical = covered_net + suppl_net
    nbe = inp["non_benefit"]["pmpm"]
    margin_pct = inp["targets"]["gain_loss_margin_pct"]
    revenue_req = (net_medical + nbe) / (1 - margin_pct)
    margin = revenue_req * margin_pct

    # Split revenue requirement into A/B (Medicare-covered) bid vs. supplemental.
    ab_share = covered_net / net_medical if net_medical else 1.0
    ab_bid = revenue_req * ab_share
    suppl_req = revenue_req - ab_bid

    bm = inp["benchmark"]
    risk = proj["risk_score"]
    plan_benchmark = bm["standardized_pmpm"] * risk
    savings = max(0.0, plan_benchmark - ab_bid)
    rebate = savings * rebate_pct(bm["star_rating"])
    basic_premium = max(0.0, ab_bid - plan_benchmark)
    suppl_premium = max(0.0, suppl_req - rebate)
    unallocated_rebate = max(0.0, rebate - suppl_req)

    return {
        "worksheet_1_2_allowed": {"completion_factor": cf, "credibility": round(z, 4),
                                  "categories": lines,
                                  "total_allowed_pmpm": round(allowed_tot, 4)},
        "worksheet_3_cost_sharing": {"member_cost_share_pct": round(cs, 6),
                                     "induced_utilization_factor": round(induced, 6)},
        "worksheet_4_revenue_requirement": {
            "net_medical_pmpm": round(net_medical, 4),
            "medicare_covered_net_pmpm": round(covered_net, 4),
            "supplemental_net_pmpm": round(suppl_net, 4),
            "non_benefit_pmpm": round(nbe, 4),
            "gain_loss_margin_pmpm": round(margin, 4),
            "gain_loss_margin_pct": margin_pct,
            "total_revenue_requirement_pmpm": round(revenue_req, 4),
        },
        "worksheet_5_benchmark": {
            "standardized_benchmark_pmpm": bm["standardized_pmpm"],
            "risk_score": risk,
            "plan_ab_benchmark_pmpm": round(plan_benchmark, 4),
            "plan_ab_bid_pmpm": round(ab_bid, 4),
            "savings_pmpm": round(savings, 4),
            "rebate_pct": rebate_pct(bm["star_rating"]),
            "rebate_pmpm": round(rebate, 4),
        },
        "worksheet_6_summary": {
            "basic_ma_premium": round(basic_premium, 2),
            "supplemental_premium_before_rebate": round(suppl_req, 2),
            "supplemental_premium": round(suppl_premium, 2),
            "unallocated_rebate_pmpm": round(unallocated_rebate, 4),
            "total_ma_premium": round(basic_premium + suppl_premium, 1),
        },
    }
