import json
from pathlib import Path

from ma_bid_pricing_agent.engine.large_claims import pool

HIST = Path(__file__).parents[1] / "plugin/data/mock/history"
history = [json.loads((HIST / f"inpatient_{y}.json").read_text()) for y in range(2021, 2026)]


def test_steps_add_up():
    r = pool(history)
    want = r["actual_pmpm"] - r["esrd_out_pmpm"] - r["excess_out_pmpm"] + r["pooling_charge_pmpm"]
    assert abs(r["adjusted_pmpm"] - want) < 1e-9


def test_2025_is_the_spike():
    by = {y["year"]: y["excess_pmpm"] for y in pool(history)["excess_by_year"]}
    assert by[2025] > 3 * max(v for k, v in by.items() if k < 2025)


def test_dialysis_member_leaves_the_base_whole():
    r = pool(history)
    esrd = [c for c in r["claimants"] if c["status"] == "esrd"]
    assert len(esrd) == 1 and abs(r["esrd_out_pmpm"] - esrd[0]["cost"] / 180000) < 1e-9


def test_higher_line_takes_less_out():
    assert pool(history, 500000)["excess_out_pmpm"] < pool(history, 250000)["excess_out_pmpm"]
