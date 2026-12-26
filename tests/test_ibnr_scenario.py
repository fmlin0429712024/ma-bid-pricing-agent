import json
from pathlib import Path

import pytest

from ma_bid_pricing_agent.cli import main
from ma_bid_pricing_agent.engine.ibnr import completion, development_factors
from ma_bid_pricing_agent.engine.ma_bid import price_ma
from ma_bid_pricing_agent.engine.scenario import apply_overrides, compare, to_markdown

ROOT = Path(__file__).parents[1]
INPUT = json.loads((ROOT / "plugin/data/mock/h9999_001.json").read_text())
TRI = json.loads((ROOT / "plugin/data/mock/h9999_001_claims_triangle.json").read_text())


def test_chain_ladder_textbook():
    # Two complete rows pay 50% then 100%; the open row should double.
    tri = [[50, 100], [60, 120], [70]]
    assert development_factors(tri) == [pytest.approx(2.0)]
    res = completion(tri)
    assert res["ultimate"] == pytest.approx(360)
    assert res["ibnr"] == pytest.approx(70)


def test_mock_completion_factor_matches_input():
    res = completion(TRI["cumulative_paid"], TRI["base_period_months"])
    assert 0.9 < res["completion_factor"] < 1.0
    assert res["completion_factor"] == INPUT["base_period"]["completion_factor"]


def test_incomplete_data_raises_cost():
    complete = dict(INPUT, base_period=dict(INPUT["base_period"], completion_factor=1.0))
    a = price_ma(INPUT, 0.15)["worksheet_4_revenue_requirement"]["net_medical_pmpm"]
    b = price_ma(complete, 0.15)["worksheet_4_revenue_requirement"]["net_medical_pmpm"]
    assert a > b


def test_overrides_relative_and_absolute():
    out = apply_overrides(INPUT, ["projection.trends.default.unit_cost=+0.01",
                                  "targets.gain_loss_margin_pct=0.03"])
    assert out["projection"]["trends"]["default"]["unit_cost"] == pytest.approx(0.04)
    assert out["targets"]["gain_loss_margin_pct"] == 0.03
    assert INPUT["targets"]["gain_loss_margin_pct"] == 0.05  # original untouched


def test_higher_trend_means_leaner_benefits_at_zero_premium():
    t = compare(INPUT, {"trend+1%": ["projection.trends.default.unit_cost=+0.01"]})
    cs = t["Member cost share %"]
    assert cs["trend+1%"] > cs["base"]
    assert "| Metric |" in to_markdown(t)


def test_cli_scenario(capsys):
    main(["scenario", str(ROOT / "plugin/data/mock/h9999_001.json"),
          "--set", "margin3:targets.gain_loss_margin_pct=0.03"])
    assert "margin3" in capsys.readouterr().out


def test_override_can_add_a_whole_drug_class():
    out = apply_overrides(INPUT, ['part_d.drug_classes.x={"scripts_per_1000": 1, "mix": {}}'])
    assert out["part_d"]["drug_classes"]["x"] == {"scripts_per_1000": 1, "mix": {}}
