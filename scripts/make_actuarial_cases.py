"""Build the actuarial review cases: the same 2021-2024 history, a different 2025 roster each time.

Fully fictional. Usage: PYTHONPATH=plugin/scripts python scripts/make_actuarial_cases.py
Group totals stay as in the main history (a simplification: the roster is what changes).
"""

import json
import shutil
from pathlib import Path

ROOT = Path(__file__).parents[1]
HIST = ROOT / "plugin/data/mock/history"
CASES = ROOT / "evals/actuarial/cases"

ROSTERS = {
    "case-01-spike": None,  # the main 2025 file as is
    "case-02-normal-year": [
        ("N01", 340000, "recovered", "66, heart attack and bypass; back at work part time."),
        ("N02", 295000, "died", "84, stroke; died in hospital in March."),
        ("N03", 410000, "ongoing", "72, heart failure; admitted four times this year."),
        ("N04", 280000, "recovered", "61, foot infection, toe amputation; healed."),
    ],
    "case-03-many-deaths": [
        ("M01", 1200000, "died", "86, kidney and heart failure, long ICU stay; died in June."),
        ("M02", 870000, "esrd", "68, kidneys failed in March; on dialysis since."),
        ("M03", 820000, "died", "91, stroke and pneumonia; died in hospice."),
        ("M04", 640000, "esrd", "73, kidneys failed in September; on dialysis since."),
        ("M05", 590000, "died", "79, sepsis after amputation; died in August."),
        ("M06", 500000, "ongoing", "70, heart failure, three admissions; still unstable."),
        ("M07", 450000, "died", "88, heart attack; died in the ER."),
        ("M08", 380000, "esrd", "75, started dialysis in November."),
        ("M09", 330000, "died", "83, pneumonia twice; died in December."),
    ],
}

for name, roster in ROSTERS.items():
    d = CASES / name
    d.mkdir(parents=True, exist_ok=True)
    for y in range(2021, 2025):
        shutil.copy(HIST / f"inpatient_{y}.json", d)
    doc = json.loads((HIST / "inpatient_2025.json").read_text())
    if roster is not None:
        doc["large_claimants"] = [{"id": i, "cost": c, "status": s, "story": t} for i, c, s, t in roster]
    (d / "inpatient_2025.json").write_text(json.dumps(doc, indent=2) + "\n")
print(f"wrote {len(ROSTERS)} cases to {CASES.relative_to(ROOT)}")
