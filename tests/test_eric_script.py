import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).parents[1]
sys.path.insert(0, str(ROOT / "ops"))
from check_eric import untraced


def test_answer_table_has_five_lines():
    turns = json.loads((ROOT / "evals/conversations/eric-script.json").read_text())["turns"]
    assert len(turns) == 5


def test_a_hand_computed_number_is_caught():
    seen = {0.048646, 1139.81}
    assert untraced("Combined is 4.86% on $1,139.81, about $3.8M a year.", seen) == ["$3.8"]


def test_trend_turn_expects_the_trend_switch():
    patterns = json.loads((ROOT / "evals/conversations/eric-script.json").read_text())["turns"][2]["commands"]
    ran = ["mabid.py scenario bid.json --trend 1", "mabid.py scenario bid.json --trend 1 --locked"]
    assert all(any(re.search(p, c) for c in ran) for p in patterns)
    assert not re.search(patterns[0], ran[1])
