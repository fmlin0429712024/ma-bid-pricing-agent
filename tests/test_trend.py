import json
from pathlib import Path

from ma_bid_pricing_agent.engine.trend import derive

ROOT = Path(__file__).parents[1]
HIST = ROOT / "plugin/data/mock/history"
history = [json.loads((HIST / f"inpatient_{y}.json").read_text()) for y in range(2021, 2026)]
bid = json.loads((ROOT / "plugin/data/mock/h9999_001.json").read_text())


def test_2025_matches_the_bid_base_year():
    row = derive(history)["rows"][-1]
    a = bid["base_period"]["categories"]["a"]
    assert abs(row["admits_per_1000"] - a["util_per_1000"]) < 0.05
    assert abs(row["cost_per_admit"] - a["cost_per_unit"]) < 1


def test_leaving_out_covid_gives_the_trend_in_the_bid():
    t = derive(history, start=2022)["trend"]
    assert abs(t["util"] - bid["projection"]["trends"]["a"]["util"]) < 0.0005
    assert abs(t["unit_cost"] - bid["projection"]["trends"]["a"]["unit_cost"]) < 0.0005


def test_keeping_covid_overstates_use():
    assert derive(history)["trend"]["util"] > 0.03


def test_2027_is_two_years_on_from_2025():
    r = derive(history, start=2022)
    p, last, t = r["projected"], r["rows"][-1], r["trend"]
    assert abs(p["cost_per_admit"] - last["cost_per_admit"] * (1 + t["unit_cost"]) ** 2) < 1e-6
