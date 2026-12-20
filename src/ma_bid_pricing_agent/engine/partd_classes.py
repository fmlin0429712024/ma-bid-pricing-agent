"""Part D from drug classes: the way a pharmacy team thinks, rolled up the way CMS asks.

Each therapeutic class has its own utilization, cost and trend (GLP-1s and cancer
drugs grow far faster than generic blood-pressure pills). Classes are projected
individually, then rolled up into the PD BPT script types (retail/mail x tier).
"""

from __future__ import annotations

from ..categories import PD_SCRIPT_TYPES


def project_class(c: dict, years: float) -> dict:
    util = c["scripts_per_1000"] * (1 + c["util_trend"]) ** years
    cost = c["cost_per_script"] * (1 + c["unit_cost_trend"]) ** years
    return {"scripts_per_1000": util, "cost_per_script": cost, "pmpm": util * cost / 12_000}


def roll_up(classes: dict[str, dict], years: float) -> tuple[dict, dict]:
    """Return (script_types, class_detail), both projected to the contract year.

    script_types: {type: {"scripts_per_1000", "allowed_per_script"}} ready for PD WS2.
    """
    agg = {t: {"scripts": 0.0, "dollars": 0.0} for t in PD_SCRIPT_TYPES}
    detail = {}
    for name, c in classes.items():
        p = project_class(c, years)
        detail[name] = {"label": c.get("label", name),
                        "scripts_per_1000": round(p["scripts_per_1000"], 2),
                        "cost_per_script": round(p["cost_per_script"], 2),
                        "allowed_pmpm": round(p["pmpm"], 4)}
        for script_type, share in c["mix"].items():
            s = p["scripts_per_1000"] * share
            agg[script_type]["scripts"] += s
            agg[script_type]["dollars"] += s * p["cost_per_script"]
    types = {t: {"scripts_per_1000": v["scripts"], "allowed_per_script": v["dollars"] / v["scripts"]}
             for t, v in agg.items() if v["scripts"] > 0}
    return types, detail
