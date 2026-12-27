"""Inpatient trend from history: price and use, each a yearly average change.

Textbook method: compound annual growth between the first and last year chosen.
One formula, no iteration. Which years to use is a judgment (e.g. leave out a COVID year).
"""

from __future__ import annotations


def totals(year: dict) -> dict:
    """Admissions per 1,000 members a year and cost per admission, all members together."""
    mm = year["member_months"]
    groups = year["groups"].values()
    admits = sum(g["member_months"] * g["admits_per_1000"] / 12000 for g in groups)
    cost = sum(g["member_months"] * g["admits_per_1000"] / 12000 * g["cost_per_admit"] for g in groups)
    return {"year": year["year"], "admits_per_1000": admits / mm * 12000, "cost_per_admit": cost / admits,
            "diabetic_share": year["groups"]["diabetic"]["member_months"] / mm}


def yearly(first: dict, last: dict, key: str) -> float:
    return (last[key] / first[key]) ** (1 / (last["year"] - first["year"])) - 1


def derive(history: list[dict], start: int | None = None, to_year: int = 2027) -> dict:
    rows = sorted((totals(y) for y in history), key=lambda r: r["year"])
    used = [r for r in rows if start is None or r["year"] >= start]
    first, last = used[0], used[-1]
    util, price = yearly(first, last, "admits_per_1000"), yearly(first, last, "cost_per_admit")
    n = to_year - last["year"]
    return {
        "rows": rows,
        "years_used": [first["year"], last["year"]],
        "trend": {"util": util, "unit_cost": price},
        "projected": {"year": to_year, "projected": True, "from_year": last["year"],
                      "admits_per_1000": last["admits_per_1000"] * (1 + util) ** n,
                      "cost_per_admit": last["cost_per_admit"] * (1 + price) ** n},
    }


def table(result: dict) -> str:
    lines = ["| Year | Diabetic share | Admits per 1,000 | Cost per admit |", "|---|---:|---:|---:|"]
    for r in result["rows"]:
        lines.append(f"| {r['year']} | {r['diabetic_share']:.1%} | {r['admits_per_1000']:,.2f} | {r['cost_per_admit']:,.2f} |")
    p, t, (a, b) = result["projected"], result["trend"], result["years_used"]
    lines.append(f"| {p['year']} (projected) | | {p['admits_per_1000']:,.2f} | {p['cost_per_admit']:,.2f} |")
    lines.append(f"\nTrend from {a} to {b}: use {t['util']:+.2%} a year, price {t['unit_cost']:+.2%} a year")
    return "\n".join(lines)
