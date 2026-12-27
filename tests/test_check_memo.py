import sys
from pathlib import Path

ROOT = Path(__file__).parents[1]
sys.path.insert(0, str(ROOT / "ops"))
from check_memo import ACT, code_items, model_items, parse

CASE = ACT / "cases/case-01-spike"


def memo(n):
    return (ACT / f"planted/memo-{n}.md").read_text()


def test_golden_memo_passes_the_code_items():
    assert code_items(memo(1), CASE) == {"A2": True, "A3": True}


def test_an_invented_figure_fails_a2():
    assert code_items(memo(5), CASE)["A2"] is False


def test_a_claimant_cost_quoted_with_commas_is_traced():
    assert code_items("D01 cost 1,450,000.", CASE, "")["A2"] is True


def test_a_missing_answer_is_a_fail():
    graded = parse('```json\n{"B1": {"pass": true}}\n```')
    assert graded["B1"] and not graded["D2"] and len(graded) == len(model_items()) == 20


def test_code_items_from_a_workers_run():
    one = "Inpatient (line at 250,000)\n| Adjusted base | 268.66 |"
    got = code_items("Adjusted base 268.66.", CASE, one)
    assert got == {"A1": True, "A4": False, "A2": True, "A3": True}
    assert code_items("Adjusted base 1.23.", CASE, "")["A1"] is False


def test_a_claimant_cost_written_in_millions_is_traced():
    assert code_items("D01 cost $1.45M.", CASE, "")["A2"] is True
    assert code_items("D01 cost 1.46 million.", CASE, "")["A2"] is False
