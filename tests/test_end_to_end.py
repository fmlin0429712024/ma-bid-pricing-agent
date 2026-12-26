import json
from pathlib import Path

import pytest
from openpyxl import Workbook, load_workbook

from ma_bid_pricing_agent.cases import load, run_case
from ma_bid_pricing_agent.engine.partd_classes import roll_up
from ma_bid_pricing_agent.publish import MAP_PATH, PublishError, cell_values, publish

ROOT = Path(__file__).parents[1]
CASES = sorted((ROOT / "plugin/use_cases").glob("*.json"))
CMAP = json.loads(MAP_PATH.read_text())


@pytest.mark.parametrize("path", CASES, ids=lambda p: p.stem)
def test_use_case_passes_and_matches_golden(path):
    res = run_case(load(path), ROOT / "plugin")
    assert res["passed"], [c for c in res["checks"] if not c["passed"]]
    pkg = res["package"]
    pkg.pop("generated_at"), pkg.pop("engine_version")
    golden = json.loads((ROOT / "tests/golden" / path.name).read_text())
    assert json.loads(json.dumps(pkg, sort_keys=True)) == golden, (
        "bid changed - if intended, run scripts/update_golden.py and review the diff")


def test_drug_classes_roll_up_preserves_dollars():
    classes = {"x": {"scripts_per_1000": 100, "cost_per_script": 50, "util_trend": 0, "unit_cost_trend": 0,
                         "mix": {"retail_generic": 0.6, "mail_generic": 0.4}}}
    types, detail = roll_up(classes, 1)
    dollars = sum(v["scripts_per_1000"] * v["allowed_per_script"] for v in types.values())
    assert dollars == pytest.approx(100 * 50)
    assert detail["x"]["allowed_pmpm"] == pytest.approx(100 * 50 / 12000, abs=1e-4)


def fake_template(path: Path, formula_at: str | None = None) -> Path:
    """Stand-in for the CMS workbook (not in the repo): right sheet names, empty cells."""
    wb = Workbook()
    wb.remove(wb.active)
    for name in ("MA Base", "MA Allowed", "MA Req Rev"):
        wb.create_sheet(name)
    if formula_at:
        sheet, cell = formula_at.split("!")
        wb[sheet][cell] = "=1+1"
    wb.save(path)
    return path


def _input_and_package():
    case = load(ROOT / "plugin/use_cases/01_ma_zero_premium.json")
    inp = json.loads((ROOT / "plugin" / case["input"]).read_text())
    return inp, run_case(case, ROOT / "plugin")["package"]


def test_publish_writes_mapped_cells(tmp_path):
    inp, pkg = _input_and_package()
    out = tmp_path / "out.xlsx"
    info = publish(inp, pkg, fake_template(tmp_path / "t.xlsx"), out)
    wb = load_workbook(out)
    assert wb["MA Base"]["D5"].value == "H9999"
    assert wb["MA Base"]["O14"].value == inp["base_period"]["member_months"]
    assert wb["MA Req Rev"]["H107"].value == pytest.approx(
        pkg["ma_bid"]["worksheet_4_revenue_requirement"]["gain_loss_margin_pmpm"])
    assert info["cells_written"] == len(cell_values(inp, pkg, CMAP))


def test_publish_refuses_to_overwrite_formulas(tmp_path):
    inp, pkg = _input_and_package()
    with pytest.raises(PublishError):
        publish(inp, pkg, fake_template(tmp_path / "t.xlsx", "MA Base!D5"), tmp_path / "o.xlsx")


REAL = ROOT / "reference/cms/BPT2027MA.xlsm"


@pytest.mark.skipif(not REAL.exists(), reason="CMS template is local-only (git-ignored)")
def test_publish_into_real_cms_template(tmp_path):
    inp, pkg = _input_and_package()
    publish(inp, pkg, REAL, tmp_path / "bpt.xlsm")


def test_patcher_touches_only_target_cells(tmp_path):
    import zipfile

    from ma_bid_pricing_agent.xlsx_patch import write_cells
    tpl = fake_template(tmp_path / "t.xlsx")
    wb = load_workbook(tpl)
    wb["MA Base"]["A1"] = "keep me"
    wb["MA Base"]["C10"] = "=1+1"
    wb.save(tpl)
    out = tmp_path / "o.xlsx"
    write_cells(tpl, out, {("MA Base", "B10"): 7.5, ("MA Base", "D2"): "x & y",
                           ("MA Base", "Z99"): 1})
    wb2 = load_workbook(out)
    ws = wb2["MA Base"]
    assert (ws["A1"].value, ws["B10"].value, ws["C10"].value) == ("keep me", 7.5, "=1+1")
    assert (ws["D2"].value, ws["Z99"].value) == ("x & y", 1)
    a, b = zipfile.ZipFile(tpl), zipfile.ZipFile(out)
    changed = {n for n in a.namelist() if a.read(n) != b.read(n)}
    assert changed <= {"xl/workbook.xml", "xl/worksheets/sheet1.xml"}
    assert b'fullCalcOnLoad="1"' in b.read("xl/workbook.xml")


def test_publish_pd_writes_script_types(tmp_path):
    from ma_bid_pricing_agent.publish import publish_pd
    case = load(ROOT / "plugin/use_cases/03_partd_drug_classes.json")
    inp = json.loads((ROOT / "plugin" / case["input"]).read_text())
    pkg = run_case(case, ROOT / "plugin")["package"]
    wb = Workbook()
    wb.remove(wb.active)
    for name in ("Drug Plan Base Financials", "Projection of Allowed-Admin"):
        wb.create_sheet(name)
    wb.save(tmp_path / "pd.xlsx")
    publish_pd(inp, pkg, tmp_path / "pd.xlsx", tmp_path / "out.xlsx")
    ws = load_workbook(tmp_path / "out.xlsx")["Projection of Allowed-Admin"]
    # base x util factor x cost factor reproduces the engine's projected PMPM
    st = pkg["part_d_bid"]["script_types"]["retail_preferred_brand"]
    proj = ws["E17"].value * ws["H17"].value * ws["F17"].value * ws["E41"].value / 12000
    assert proj == pytest.approx(st["allowed_pmpm"], rel=1e-4)


REAL_PD = ROOT / "reference/cms/BPT2027PD.xlsm"


@pytest.mark.skipif(not REAL_PD.exists(), reason="CMS template is local-only (git-ignored)")
def test_publish_into_real_cms_pd_template(tmp_path):
    from ma_bid_pricing_agent.publish import publish_pd
    case = load(ROOT / "plugin/use_cases/04_partd_new_drug.json")
    res = run_case(case, ROOT / "plugin")
    from ma_bid_pricing_agent.engine.scenario import apply_overrides
    inp = apply_overrides(json.loads((ROOT / "plugin" / case["input"]).read_text()), case["overrides"])
    publish_pd(inp, res["package"], REAL_PD, tmp_path / "pd.xlsm")
