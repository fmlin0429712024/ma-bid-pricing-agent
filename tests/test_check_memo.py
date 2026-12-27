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


def test_a_missing_answer_is_a_fail():
    graded = parse('```json\n{"B1": {"pass": true}}\n```')
    assert graded["B1"] and not graded["D2"] and len(graded) == len(model_items()) == 20
