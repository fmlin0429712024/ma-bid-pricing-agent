"""Generate five years of synthetic inpatient history for H9999-001 (2021-2025), plus the 2027 projection.

Fully fictional. The story: diabetic members are a growing share, admit about 2.4 times as often and cost
about 1.2 times as much per stay (complications: heart, stroke, kidney, feet, infections). 2021 is a COVID
year with fewer admissions. 2025 totals match the inpatient line (category a) of data/mock/h9999_001.json,
and 2022-2025 grow at the inpatient trend in that file, so derived and typed trends agree.

Usage: PYTHONPATH=plugin/scripts python scripts/make_history.py
"""

import json
from pathlib import Path

from ma_bid_pricing_agent.engine.trend import derive

ROOT = Path(__file__).parents[1]
MOCK = ROOT / "plugin/data/mock"
OUT = MOCK / "history"

bid = json.loads((MOCK / "h9999_001.json").read_text())
base = bid["base_period"]["categories"]["a"]
trend = bid["projection"]["trends"]["a"]
MM = {2021: 168000, 2022: 171000, 2023: 174000, 2024: 177000, 2025: bid["base_period"]["member_months"]}
SHARE = {2021: 0.27, 2022: 0.28, 2023: 0.285, 2024: 0.29, 2025: 0.30}
ADMIT_RATIO, COST_RATIO, COVID_DIP = 2.4, 1.2, 0.88

# Large claimants: diabetic members whose inpatient cost in the year topped $250,000. Already inside the
# group totals above. Earlier years: amounts only. 2025 (a bad year): ten people, each with a one-line story.
LARGE = {
    2021: [310000, 280000, 420000],
    2022: [295000, 360000, 330000, 510000],
    2023: [270000, 390000, 455000, 300000],
    2024: [340000, 610000, 285000, 380000, 320000],
}
LARGE_2025 = [
    ("D01", 1450000, "died", "82, heart failure and kidney failure, three long ICU stays; died in October."),
    ("D02", 980000, "esrd", "71, kidneys failed in August; on dialysis three times a week since."),
    ("D03", 760000, "recovered", "58, foot infection, below-knee amputation; walking with a prosthesis, home since spring."),
    ("D04", 690000, "left_plan", "67, stroke and long rehab; moved to her daughter's state and left the plan in December."),
    ("D05", 640000, "ongoing", "76, second heart bypass; still in and out of hospital with heart failure."),
    ("D06", 520000, "recovered", "63, sepsis from a foot ulcer, two weeks in ICU; fully recovered."),
    ("D07", 470000, "ongoing", "79, repeated amputations on both feet; wound care continues."),
    ("D08", 410000, "died", "88, stroke followed by pneumonia; died in hospice."),
    ("D09", 360000, "recovered", "69, heart attack and stents; stable on medication."),
    ("D10", 320000, "ongoing", "74, kidney disease getting worse; nephrologist expects dialysis within a year."),
]


def year(y: int) -> dict:
    k = 2025 - max(y, 2022)
    admits = base["util_per_1000"] / (1 + trend["util"]) ** k * (COVID_DIP if y == 2021 else 1)
    cost = base["cost_per_unit"] / (1 + trend["unit_cost"]) ** (2025 - y)
    s = SHARE[y]
    other_rate = admits / (s * ADMIT_RATIO + 1 - s)
    d_admits, o_admits = s * ADMIT_RATIO * other_rate, (1 - s) * other_rate
    other_cost = cost * (d_admits + o_admits) / (d_admits * COST_RATIO + o_admits)
    mm = MM[y]
    return {"$comment": "SYNTHETIC DATA - fictional plan H9999-001, inpatient only.",
            "year": y, "member_months": mm,
            "note": "COVID year: fewer admissions" if y == 2021 else ("a bad year: the plan lost money" if y == 2025 else ""),
            "large_claimants": ([{"id": i, "cost": c, "status": st, "story": t} for i, c, st, t in LARGE_2025]
                                if y == 2025 else [{"cost": c} for c in LARGE[y]]),
            "groups": {
                "diabetic": {"member_months": round(mm * s), "admits_per_1000": round(ADMIT_RATIO * other_rate, 2),
                             "cost_per_admit": round(COST_RATIO * other_cost, 2)},
                "other": {"member_months": mm - round(mm * s), "admits_per_1000": round(other_rate, 2),
                          "cost_per_admit": round(other_cost, 2)}}}


OUT.mkdir(exist_ok=True)
history = []
for y in MM:
    doc = year(y)
    history.append(doc)
    (OUT / f"inpatient_{y}.json").write_text(json.dumps(doc, indent=2) + "\n")
res = derive(history, start=2022)
proj = {"$comment": "PROJECTED, not actual: 2025 x (1 + trend)^2. Written by mabid trend --from 2022.",
        **{k: round(v, 2) if isinstance(v, float) else v for k, v in res["projected"].items()},
        "trend": {k: round(v, 4) for k, v in res["trend"].items()}, "years_used": res["years_used"]}
(OUT / "inpatient_2027_projected.json").write_text(json.dumps(proj, indent=2) + "\n")
print(f"wrote {len(history) + 1} files to {OUT.relative_to(ROOT)}")
