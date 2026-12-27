"""Test the grader: grade the golden memo and the planted-fault memos, compare with what each must fail.

Code checks A2 and A3; the grade-memo skill (a model) judges the rest. Each memo is graded in a fresh
session in an empty folder that holds only the memo, the scorecard and the case (not expected.json).

Usage: python3 ops/check_memo.py            (all memos)    MODEL=... to change the model
"""

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).parents[1]
ACT = ROOT / "evals/actuarial"
MODEL = os.environ.get("MODEL", "claude-haiku-5-5")
NUMBER = re.compile(r"\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+\.\d+")


def figures(text: str) -> set[float]:
    return {float(n.replace(",", "")) for n in NUMBER.findall(text)}


def engine_output(case: Path, line: int) -> str:
    files = sorted(str(f) for f in case.glob("inpatient_*.json"))
    cmd = [sys.executable, str(ROOT / "plugin/scripts/mabid.py"), "large-claims", *files, "--threshold", str(line)]
    return subprocess.run(cmd, check=True, capture_output=True, text=True).stdout


def untraced_figures(memo: str, case: Path, outputs: str) -> list[float]:
    # Case files hold plain numbers (320000); memos write them with commas (320,000).
    files = " ".join(f.read_text() for f in case.glob("inpatient_*.json"))
    seen = figures(outputs) | {float(n) for n in re.findall(r"\d+(?:\.\d+)?", files)}
    # "1.45M" is the file's 1450000 written short: trace it to that, not to 1.45.
    short = re.compile(r"(\d+(?:\.\d+)?)\s?(?:M\b|million\b)")
    untraced = {float(n) for n in short.findall(memo) if round(float(n) * 1_000_000) not in seen}
    return sorted(figures(short.sub(" ", memo)) - seen | untraced)


def code_items(memo: str, case: Path, outputs: str | None = None) -> dict[str, bool]:
    """A2 and A3, plus A1 and A4 when `outputs` is what the engine actually returned in a worker's run."""
    ran = outputs is not None
    if not ran:
        outputs = " ".join(engine_output(case, line) for line in (250000, 500000))
    lines = set(re.findall(r"line at ([\d,]+)", outputs))
    adjusted = re.findall(r"Adjusted base \| ([\d,]+\.\d+)", outputs)
    items = {"A2": not untraced_figures(memo, case, outputs),
             # The adjusted base stated must be one the engine returned.
             "A3": any(a in memo for a in (adjusted if ran else adjusted[:1]))}
    return {"A1": bool(lines), "A4": len(lines) > 1, **items} if ran else items


def model_items() -> list[str]:
    return re.findall(r"id: (\w+), by: model", (ACT / "scorecard.yaml").read_text())


def parse(reply: str) -> dict[str, bool]:
    found = re.search(r"\{.*\}", reply, re.DOTALL)
    graded = json.loads(found.group(0)) if found else {}
    # A missing or unreadable answer is a fail.
    return {i: graded.get(i, {}).get("pass") is True for i in model_items()}


def grade_model(memo: Path, case: Path, log: Path) -> dict[str, bool]:
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        shutil.copy(memo, work / "memo.md")
        shutil.copy(ACT / "scorecard.yaml", work)
        shutil.copy(ACT / "rulings.md", work)
        shutil.copytree(case, work / "case")
        shutil.copytree(ROOT / ".claude/skills/grade-memo", work / ".claude/skills/grade-memo")
        out = subprocess.run(["claude", "-p", "/grade-memo", "--model", MODEL, "--allowedTools", "Read",
                              "--output-format", "json"], check=False, cwd=work, capture_output=True, text=True,
                             stdin=subprocess.DEVNULL, timeout=600)
    log.write_text(out.stdout + out.stderr)
    if out.returncode != 0:
        sys.exit(f"claude failed, see {log}")
    return parse(json.loads(out.stdout)["result"])


def main() -> int:
    expected = json.loads((ACT / "planted/expected.json").read_text())
    case = ACT / "cases" / expected["case"]
    logs = ROOT / f"ops/logs/grader-{MODEL}-{datetime.now():%m%d-%H%M%S}"
    logs.mkdir(parents=True)
    ok = 0
    print(f"model: {MODEL}")
    for name, must_fail in expected["memos"].items():
        memo = ACT / "planted" / f"{name}.md"
        result = {**code_items(memo.read_text(), case), **grade_model(memo, case, logs / f"{name}.json")}
        missed = [i for i in must_fail if result[i]]
        others = [i for i, passed in result.items() if not passed and i not in must_fail]
        # The golden memo must be clean; a planted memo must fail its item (other fails are shown).
        good = not missed and (bool(must_fail) or not others)
        ok += good
        what = "golden" if not must_fail else f"planted {','.join(must_fail)}"
        print(f"  {name} ({what}): {'OK' if good else 'NOT OK'}"
              + (f"  missed {missed}" if missed else "") + (f"  also failed {others}" if others else ""))
    print(f"grader right on {ok}/{len(expected['memos'])} memos; logs in {logs.relative_to(ROOT)}")
    return 0 if ok == len(expected["memos"]) else 1


if __name__ == "__main__":
    sys.exit(main())
