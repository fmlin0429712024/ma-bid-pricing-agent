import json

from mabid_dev.evals import evaluate, gate, load_cases, run_case
from mabid_dev.pdlc import _verdict, simulate, suggest


def test_scoreboard_all_green_and_segmented():
    rep = evaluate()
    s = rep["score"]
    assert set(s["by_segment"]) == {"ma", "partd"}
    assert s["held_out"]["total"] >= 3
    assert all(r["passed"] for r in rep["results"]), [r["id"] for r in rep["results"] if not r["passed"]]


def test_relative_checks_can_fail():
    case = {"id": "x", "segment": "ma", "given": {"input": "plugin/data/mock/h9999_001.json"},
            "when": ["projection.trends.default.unit_cost=+0.01"],
            "then": {"ma_bid.worksheet_3_cost_sharing.member_cost_share_pct": "lower"}}
    assert not run_case(case)["passed"]


def test_gate_flags_a_segment_drop(tmp_path):
    base = tmp_path / "baseline.json"
    base.write_text(json.dumps({"score": {"by_segment": {"ma": {"rate": 1.0}}}}))
    current = {"score": {"by_segment": {"ma": {"rate": 0.8, "passed": 4, "total": 5}}}}
    assert gate(current, base) == ["ma: 80% < baseline 100%"]


def test_simulated_users_write_an_ops_log(tmp_path):
    log = tmp_path / "runs.jsonl"
    sim = simulate(log)
    lines = [json.loads(x) for x in log.read_text().splitlines()]
    assert sim["runs"] == len(lines) > 0 and all(x["simulated"] for x in lines)


def test_decide_suggestions():
    assert _verdict(0.95, {"pass": 0.9, "kill": 0.7}) == "continue"
    assert _verdict(0.8, {"pass": 0.9, "kill": 0.7}) == "pivot"
    assert _verdict(0.5, {"pass": 0.9, "kill": 0.7}) == "kill"
    out = {d["id"]: d["suggestion"] for d in suggest(evaluate(), None)}
    assert out["H1-engine"] == "continue"
    assert all(out[h].startswith("no data") for h in ("H1-conversation", "H2-value", "H3-adopt"))


def test_every_persona_ask_is_a_real_case():
    import yaml

    from mabid_dev.evals import ROOT
    ids = {c["id"] for c in load_cases()}
    personas = yaml.safe_load((ROOT / "ops/personas.yaml").read_text())["personas"]
    assert all(a in ids for p in personas for a in p["asks"])


def test_plugin_ships_only_the_product(tmp_path):
    import subprocess
    import sys
    import zipfile

    from ma_bid_pricing_agent import __version__
    from mabid_dev.evals import ROOT
    subprocess.run([sys.executable, str(ROOT / "scripts/build_plugin.py")], check=True,
                   capture_output=True)
    names = zipfile.ZipFile(ROOT / "dist" / f"ma-bid-pricing-{__version__}.zip").namelist()
    assert "ma-bid-pricing/.claude-plugin/plugin.json" in names
    assert any(n.startswith("ma-bid-pricing/skills/start-bid-analysis/") for n in names)
    assert any(n.startswith("ma-bid-pricing/agents/bid-reviewer") for n in names)
    assert not any("pr-review" in n or "personas" in n or "evals" in n for n in names)


def test_plugin_runs_on_its_own(tmp_path):
    """Unzip the release and price a bid with nothing installed: no clone, no pip, no site-packages."""
    import subprocess
    import sys
    import zipfile

    from ma_bid_pricing_agent import __version__
    from mabid_dev.evals import ROOT
    subprocess.run([sys.executable, str(ROOT / "scripts/build_plugin.py")], check=True,
                   capture_output=True)
    zipfile.ZipFile(ROOT / "dist" / f"ma-bid-pricing-{__version__}.zip").extractall(tmp_path)
    plugin = tmp_path / "ma-bid-pricing"
    run = subprocess.run([sys.executable, "-I", "-S", str(plugin / "scripts/mabid.py"), "case",
                          str(plugin / "use_cases/01_ma_zero_premium.json"), "-o", str(tmp_path / "out")],
                         check=False, cwd=tmp_path, capture_output=True, text=True)
    assert run.returncode == 0, run.stderr
    assert "[PASS] 01_ma_zero_premium" in run.stdout
    assert not any(plugin.rglob("evals.py")) and not any(plugin.rglob("pdlc.py"))
