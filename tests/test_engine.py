import json
from pathlib import Path

import jsonschema
import pytest

from ma_bid_pricing_agent.engine.credibility import blend, credibility
from ma_bid_pricing_agent.engine.goal_seek import GoalSeekError, goal_seek
from ma_bid_pricing_agent.engine.ma_bid import price_ma
from ma_bid_pricing_agent.engine.projection import CategoryExperience, project
from ma_bid_pricing_agent.pipeline import run

ROOT = Path(__file__).parents[1]
INPUT = json.loads((ROOT / "plugin/data/mock/h9999_001.json").read_text())


def schema(name):
    return json.loads((ROOT / "plugin/schemas" / name).read_text())


def test_pmpm_and_projection():
    e = CategoryExperience(util_per_1000=1200, cost_per_unit=100)
    assert e.pmpm == pytest.approx(10.0)
    p = project(e, years=2, util_trend=0.0, unit_cost_trend=0.1)
    assert p.pmpm == pytest.approx(12.1)


def test_credibility():
    assert credibility(500) == 0.0
    assert credibility(6000) == pytest.approx(0.5)
    assert credibility(1_000_000) == 1.0
    assert blend(100, 80, 0.25) == pytest.approx(85)


def test_goal_seek():
    x, _ = goal_seek(lambda v: v * v, 2.0, 0, 2)
    assert x == pytest.approx(2 ** 0.5, abs=1e-5)
    with pytest.raises(GoalSeekError):
        goal_seek(lambda v: v, 5, 0, 1)


def test_input_matches_schema():
    jsonschema.validate(INPUT, schema("bid_input.schema.json"))


def test_margin_hits_target():
    ws4 = price_ma(INPUT)["worksheet_4_revenue_requirement"]
    assert ws4["gain_loss_margin_pmpm"] / ws4["total_revenue_requirement_pmpm"] == pytest.approx(
        INPUT["targets"]["gain_loss_margin_pct"], abs=1e-5)


def test_richer_benefits_cost_more():
    rich = price_ma(INPUT, cost_share_pct=0.05)["worksheet_4_revenue_requirement"]
    lean = price_ma(INPUT, cost_share_pct=0.25)["worksheet_4_revenue_requirement"]
    assert rich["net_medical_pmpm"] > lean["net_medical_pmpm"]


def test_pipeline_package_valid_and_deterministic():
    a, b = run(INPUT), run(INPUT)
    jsonschema.validate(a, schema("bid_package.schema.json"))
    a.pop("generated_at"), b.pop("generated_at")
    assert a == b
    assert a["ma_bid"]["worksheet_6_summary"]["total_ma_premium"] == pytest.approx(0.0, abs=0.05)
