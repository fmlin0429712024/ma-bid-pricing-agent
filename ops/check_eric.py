"""Grade one Eric run by code: python3 ops/check_eric.py <log folder> [...].

Per turn: the expected command ran, the expected figures are in the reply, and every dollar amount
and two-decimal percentage in the reply appears in something the model was given by a tool.
"""

import json
import re
import sys
from pathlib import Path

SCRIPT = Path(__file__).parents[1] / "evals" / "conversations" / "eric-script.json"
NUMBER = re.compile(r"-?\d[\d,]*(?:\.\d+)?")
QUOTED = re.compile(r"\$\s?(\d[\d,]*(?:\.\d+)?)|(\d+\.\d\d)\s?%")


def read_turn(path: Path) -> tuple[str, str, str]:
    """(commands the model issued, tool output it received, its replies) for one log."""
    calls, outputs, replies = [], [], []
    for line in path.read_text().splitlines():
        event = json.loads(line)
        if event.get("type") == "result":
            replies.append(event.get("result") or "")
            continue
        message = event.get("message")
        content = message.get("content") if isinstance(message, dict) else None
        for block in content if isinstance(content, list) else []:
            if block.get("type") == "tool_use":
                calls.append(json.dumps(block["input"]).replace('\\"', ""))
            elif block.get("type") == "tool_result" and not block.get("is_error"):
                outputs.append(json.dumps(block.get("content")))
    return "\n".join(calls), "\n".join(outputs), "\n".join(replies)


def untraced(reply: str, seen: set[float]) -> list[str]:
    bad = []
    for money, pct in QUOTED.findall(reply):
        text = (money or pct).replace(",", "")
        places = len(text.partition(".")[2])
        value = float(text)
        # Engine output holds ratios (0.048646); replies quote percentages (4.86).
        if not any(round(x * k, places) == value for x in seen for k in ((100, 1) if pct else (1,))):
            bad.append(f"${money}" if money else f"{pct}%")
    return sorted(set(bad))


def check(folder: Path, turns: list[dict]) -> list[list[str]]:
    seen: set[float] = set()
    problems = []
    for i, turn in enumerate(turns, 1):
        path = folder / f"log{i}.jsonl"
        if not path.exists():
            problems.append(["no log"])
            continue
        calls, outputs, reply = read_turn(path)
        # Figures the user said himself are fine to repeat.
        for text in (outputs, turn["say"]):
            seen |= {abs(float(n.replace(",", ""))) for n in NUMBER.findall(text)}
        found = [f"command not run: {c}" for c in turn["commands"] if not re.search(c, calls)]
        found += [f"reply lacks: {r}" for r in turn["reply"] if not re.search(r, reply)]
        if bad := untraced(reply, seen):
            found.append("not from the engine: " + ", ".join(bad))
        problems.append(found)
    return problems


def main(folders: list[str]) -> int:
    turns = json.loads(SCRIPT.read_text())["turns"]
    clean = 0
    for folder in folders:
        problems = check(Path(folder), turns)
        clean += not any(problems)
        print(folder)
        for i, found in enumerate(problems, 1):
            print(f"  turn {i}: {'PASS' if not found else 'FAIL  ' + ' | '.join(found)}")
    print(f"runs fully passed: {clean}/{len(folders)}")
    return 0 if clean == len(folders) else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
