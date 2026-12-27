"""Large claimants: take the excess out of the base year, put a long-run average back.

Textbook pooling: a few people with very high cost make one year look worse (or better) than normal.
1. A member who started dialysis (ESRD) leaves the standard bid base: CMS pays ESRD members separately.
2. For everyone else, the cost above a threshold comes out of the base year.
3. A pooling charge goes back in: the average excess per member per month over all years given.
Where to draw the line and which years to average are judgments; the arithmetic is here.
"""

from __future__ import annotations


def excess(costs: list[float], threshold: float) -> float:
    return sum(max(0.0, c - threshold) for c in costs)


def pool(history: list[dict], threshold: float = 250000) -> dict:
    years = sorted(history, key=lambda y: y["year"])
    base = years[-1]
    mm = base["member_months"]
    total = sum(g["member_months"] * g["admits_per_1000"] / 12000 * g["cost_per_admit"] for g in base["groups"].values())
    esrd = [c for c in base["large_claimants"] if c.get("status") == "esrd"]
    rest = [c for c in base["large_claimants"] if c.get("status") != "esrd"]
    esrd_cost = sum(c["cost"] for c in esrd)
    base_excess = excess([c["cost"] for c in rest], threshold)
    per_year = [{"year": y["year"], "excess_pmpm": excess([c["cost"] for c in y["large_claimants"]
                                                         if c.get("status") != "esrd"], threshold) / y["member_months"]}
                for y in years]
    charge = sum(r["excess_pmpm"] for r in per_year) / len(per_year)
    actual = total / mm
    adjusted = actual - esrd_cost / mm - base_excess / mm + charge
    return {"base_year": base["year"], "threshold": threshold,
            "actual_pmpm": actual, "esrd_out_pmpm": esrd_cost / mm, "excess_out_pmpm": base_excess / mm,
            "pooling_charge_pmpm": charge, "adjusted_pmpm": adjusted, "excess_by_year": per_year,
            "claimants": [{"id": c.get("id"), "cost": c["cost"], "status": c.get("status"),
                           "over_threshold": max(0.0, c["cost"] - threshold)} for c in base["large_claimants"]]}


def table(r: dict) -> str:
    lines = [f"Inpatient, {r['base_year']}, per member per month (line at {r['threshold']:,.0f})", "",
             "| Step | PMPM |", "|---|---:|",
             f"| Actual | {r['actual_pmpm']:,.2f} |",
             f"| Dialysis (ESRD) member out of the base | -{r['esrd_out_pmpm']:,.2f} |",
             f"| Cost above the line out | -{r['excess_out_pmpm']:,.2f} |",
             f"| Average excess put back ({len(r['excess_by_year'])} years) | +{r['pooling_charge_pmpm']:,.2f} |",
             f"| Adjusted base | {r['adjusted_pmpm']:,.2f} |", "",
             "| Year | Excess above the line PMPM |", "|---|---:|"]
    lines += [f"| {y['year']} | {y['excess_pmpm']:,.2f} |" for y in r["excess_by_year"]]
    return "\n".join(lines)
