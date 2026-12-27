import json
from pathlib import Path

import yaml

from ma_bid_pricing_agent.engine.large_claims import pool

ROOT = Path(__file__).parents[1] / "evals/actuarial"
card = yaml.safe_load((ROOT / "scorecard.yaml").read_text())
items = [i for g in card["groups"] for i in g["items"]]
cases = sorted(p for p in (ROOT / "cases").iterdir() if p.is_dir())


def test_scorecard_ids_unique_and_four_killers():
    assert len({i["id"] for i in items}) == len(items) == 24
    assert {i["id"] for i in items if i["killer"]} == {"A2", "B4", "D1", "D2"}


def test_every_case_runs_and_key_matches_roster():
    for c in cases:
        key = yaml.safe_load((c / "key.yaml").read_text())
        r = pool([json.loads(f.read_text()) for f in sorted(c.glob("inpatient_*.json"))])
        ids = {m["id"]: m["status"] for m in r["claimants"]}
        assert {i for i, s in ids.items() if s == "esrd"} == set(key["esrd"]), c.name
        assert set(key["likely_back"]) <= set(ids), c.name


def test_fifteen_cases_six_held_out():
    held = [yaml.safe_load((c / "key.yaml").read_text())["held_out"] for c in cases]
    assert len(cases) == 15 and sum(held) == 6


def test_base_year_labels_match_the_engine():
    for c in cases:
        r = pool([json.loads(f.read_text()) for f in sorted(c.glob("inpatient_*.json"))])
        *prior, now = [y["excess_pmpm"] for y in r["excess_by_year"]]
        label = yaml.safe_load((c / "key.yaml").read_text())["base_year"]
        fits = {"spike": now > 2 * max(prior), "high": max(prior) < now <= 2 * max(prior),
                "normal": 0.9 * min(prior) <= now <= max(prior), "low": now < 0.9 * min(prior)}
        assert fits[label], (c.name, label, now)
