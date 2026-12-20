"""Publish a bid package into a copy of the official CMS MA BPT workbook.

Only *input* cells are written (the template's own formulas do the rest), using
`schemas/bpt_ma_2027_cell_map.json`. Every target cell is checked to be unlocked
and formula-free in the template before anything is written, so a wrong map fails
loudly instead of overwriting CMS logic. Macros (.xlsm) are preserved.
"""

from __future__ import annotations

import json
from pathlib import Path

from openpyxl import load_workbook

from .categories import MA_SERVICE_CATEGORIES

MAP_PATH = Path(__file__).resolve().parents[2] / "schemas" / "bpt_ma_2027_cell_map.json"


class PublishError(ValueError):
    pass


def cell_values(inp: dict, pkg: dict, cmap: dict) -> dict[tuple[str, str], object]:
    """Resolve the map into {(sheet, cell): value}."""
    plan, base, proj = inp["plan"], inp["base_period"], inp["projection"]
    ws12 = pkg["ma_bid"]["worksheet_1_2_allowed"]
    ws4 = pkg["ma_bid"]["worksheet_4_revenue_requirement"]
    years = proj["years"]
    out: dict[tuple[str, str], object] = {}

    h = cmap["header"]
    for sheet in h["sheets"]:
        for key, cell in h["cells"].items():
            out[(sheet, cell)] = {"contract": plan["contract"], "plan_id": plan["plan_id"],
                                  "segment": plan.get("segment", "0"),
                                  "plan_name": plan.get("name", ""),
                                  "plan_type": plan.get("type", ""),
                                  "org_name": plan.get("org_name", "Demo Health (synthetic)")}[key]

    b = cmap["ws1_base"]
    out[(b["sheet"], b["member_months"])] = base["member_months"]
    for c in b["risk_score"]:
        out[(b["sheet"], c)] = base.get("risk_score", 1.0)
    cf = base.get("completion_factor", 1.0)
    out[(b["sheet"], b["completion_factor"])] = cf
    bib = b["bids_in_base"]
    out[(b["sheet"], bib["member_months_cell"])] = base["member_months"]
    induced = pkg["ma_bid"]["worksheet_3_cost_sharing"]["induced_utilization_factor"]

    rows = b["category_rows"]
    cols = b["columns"]
    cs = plan["member_cost_share_pct"]
    for code in MA_SERVICE_CATEGORIES:
        if code not in base["categories"] or code not in rows:
            continue
        r = rows[code]
        e = base["categories"][code]
        util = e["util_per_1000"] / cf  # completed for IBNR
        allowed = util * e["cost_per_unit"] / 12_000
        t = proj["trends"].get(code, proj["trends"]["default"])
        out[(b["sheet"], f"{cols['util_per_1000']}{r}")] = round(util, 2)
        out[(b["sheet"], f"{cols['benefit_plan_change_factor']}{r}")] = round(induced, 6)
        out[(b["sheet"], f"{cols['allowed_pmpm']}{r}")] = round(allowed, 2)
        out[(b["sheet"], f"{cols['net_pmpm']}{r}")] = round(allowed * (1 - cs), 2)
        out[(b["sheet"], f"{cols['util_trend_factor']}{r}")] = round((1 + t["util"]) ** years, 4)
        out[(b["sheet"], f"{cols['unit_cost_trend_factor']}{r}")] = round(
            (1 + t["unit_cost"]) ** years, 4)

    a = cmap["ws2_allowed"]
    for code, r in a["category_rows"].items():
        line = ws12["categories"].get(code)
        if line is None:
            continue
        util = base["categories"][code]["util_per_1000"] / base.get("completion_factor", 1.0)
        out[(a["sheet"], f"{a['columns']['manual_util_per_1000']}{r}")] = round(util, 2)
        out[(a["sheet"], f"{a['columns']['manual_pmpm']}{r}")] = round(line["manual_pmpm"], 2)
        out[(a["sheet"], f"{a['columns']['credibility']}{r}")] = ws12["credibility"]

    n = cmap["ws4_req_rev"]
    out[(n["sheet"], n["direct_admin_pmpm"])] = ws4["non_benefit_pmpm"]
    out[(n["sheet"], n["gain_loss_margin_pmpm"])] = ws4["gain_loss_margin_pmpm"]
    return out


def validate_targets(wb, values: dict) -> list[str]:
    problems = []
    for sheet, cell in values:
        if sheet not in wb.sheetnames:
            problems.append(f"missing sheet {sheet!r}")
            continue
        c = wb[sheet][cell]
        if isinstance(c.value, str) and c.value.startswith("="):
            problems.append(f"{sheet}!{cell} holds a formula")
        if wb[sheet].protection.sheet and c.protection.locked:
            problems.append(f"{sheet}!{cell} is a locked cell")
    return problems


def publish(inp: dict, pkg: dict, template: str | Path, output: str | Path,
            cmap: dict | None = None) -> dict:
    cmap = cmap or json.loads(MAP_PATH.read_text())
    values = cell_values(inp, pkg, cmap)
    wb = load_workbook(template, keep_vba=str(template).endswith(".xlsm"))
    problems = validate_targets(wb, values)
    if problems:
        raise PublishError("cell map does not fit template: " + "; ".join(problems[:5]))
    for (sheet, cell), v in values.items():
        wb[sheet][cell] = v
    Path(output).parent.mkdir(parents=True, exist_ok=True)
    wb.save(output)
    return {"output": str(output), "cells_written": len(values)}
