"""Generate the synthetic inputs. Fully fictional; seeded for reproducibility.

Usage: python scripts/make_mock_data.py
Writes data/mock/h9999_001.json and data/mock/h9999_001_claims_triangle.json
"""

import json
import random
from pathlib import Path

from ma_bid_pricing_agent.engine.ibnr import completion

rng = random.Random(2027)

# (util/1000, cost/unit) for a fictional mid-size HMO, roughly in line with public MA averages
BASE = {
    "a": (230, 15500), "b": (95, 5100), "c": (900, 230), "d": (260, 520),
    "e": (1400, 95), "f": (550, 1350), "g": (260, 3300), "h": (3800, 130),
    "i": (18500, 140), "j": (1100, 760), "k": (600, 110), "l": (180, 45),
    "m": (1500, 70), "n": (600, 80), "o": (90, 600), "p": (200, 60), "q": (150, 50),
}


def jitter(x: float, pct: float = 0.04) -> float:
    return round(x * (1 + rng.uniform(-pct, pct)), 2)


cats = {k: {"util_per_1000": jitter(u), "cost_per_unit": jitter(c)} for k, (u, c) in BASE.items()}
manual = {k: {"pmpm": round(u * c / 12000 * 1.09 * (1 + rng.uniform(-0.03, 0.03)), 2)}
          for k, (u, c) in BASE.items()}

scripts = {
    "retail_generic": (14000, 14), "retail_preferred_brand": (2200, 480),
    "retail_non_preferred_brand": (600, 520), "retail_specialty": (90, 6500),
    "mail_generic": (6000, 30), "mail_preferred_brand": (700, 1300),
    "mail_non_preferred_brand": (150, 1400), "mail_specialty": (10, 6400),
}

doc = {
    "$comment": "SYNTHETIC DATA - fictional plan H9999-001 for demonstration only.",
    "contract_year": 2027,
    "plan": {"contract": "H9999", "plan_id": "001", "segment": "0", "name": "Demo Health Advantage HMO",
             "type": "HMO", "member_cost_share_pct": 0.15},
    "base_period": {"incurred_from": "2025-01-01", "incurred_to": "2025-12-31",
                    "member_months": 180000, "risk_score": 1.02, "categories": cats},
    "projection": {"years": 2.0, "risk_score": 1.03, "induced_util_elasticity": 0.5,
                   "trends": {"default": {"util": 0.015, "unit_cost": 0.03},
                              "a": {"util": 0.005, "unit_cost": 0.035},
                              "j": {"util": 0.04, "unit_cost": 0.05}}},
    "manual_rate": {"source": "synthetic industry manual", "categories": manual},
    "credibility": {"full": 24000, "minimum": 1000},
    "non_benefit": {"pmpm": 95.0},
    "benchmark": {"standardized_pmpm": 1120.0, "star_rating": 4.0},
    "targets": {"gain_loss_margin_pct": 0.05, "partd_margin_pct": 0.04,
                "goal_seek": {"lever": "member_cost_share_pct", "target_premium": 0.0,
                              "min": 0.0, "max": 0.4}},
    "part_d": {"member_months": 170000, "member_cost_share_pct": 0.25, "rebates_pmpm": 38.0,
               "non_benefit_pmpm": 14.0,
               "scripts": {k: {"scripts_per_1000": jitter(u), "allowed_per_script": jitter(c)}
                           for k, (u, c) in scripts.items()},
               "trends": {"default": {"util": 0.02, "unit_cost": 0.04},
                          "retail_specialty": {"util": 0.06, "unit_cost": 0.08}},
               "manual_rate": {}},
}
# Paid-claims triangle: 24 incurred months (2024-01..2025-12), paid through 2026-03.
PATTERN = [0.34, 0.69, 0.84, 0.915, 0.955, 0.975, 0.986, 0.992, 0.996, 0.998, 0.999, 1.0]
months = [f"{y}-{m:02d}" for y in (2024, 2025) for m in range(1, 13)]
tri = []
for i, _ in enumerate(months):
    ultimate = 180000 / 12 * 1050 * (1 + rng.uniform(-0.05, 0.05)) * (1.04 ** (i / 12))
    lags = 24 - i + 3  # months of development observed by 2026-03
    row = []
    for k in range(lags):
        p = PATTERN[min(k, len(PATTERN) - 1)] * (1 + rng.uniform(-0.01, 0.01))
        row.append(round(ultimate * min(p, 1.0), 2))
    tri.append(sorted(row))
triangle = {"$comment": "SYNTHETIC paid-claims triangle for H9999-001 (cumulative, $)",
            "incurred_months": months, "paid_through": "2026-03", "base_period_months": 12,
            "cumulative_paid": tri}
cf = completion(tri, 12)["completion_factor"]
doc["base_period"]["paid_through"] = "2026-03-31"
doc["base_period"]["completion_factor"] = cf

out = Path(__file__).parents[1] / "data" / "mock"
(out / "h9999_001_claims_triangle.json").write_text(json.dumps(triangle, indent=1) + "\n")
(out / "h9999_001.json").write_text(json.dumps(doc, indent=2) + "\n")
print(f"completion factor {cf}")
