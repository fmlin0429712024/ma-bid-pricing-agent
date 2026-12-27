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
            "note": "COVID year: fewer admissions" if y == 2021 else "",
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
