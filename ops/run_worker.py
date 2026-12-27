"""Run the worker on each actuarial case, then grade its memo.

The worker (adjust-large-claimants, from the plugin) gets the five history files only, never the key,
in an empty folder. Code checks A1-A4 from its log; the grade-memo skill judges the other 20 items.
Held-out cases print the score only.

Usage: python3 ops/run_worker.py [case ...]     MODEL=... to change the model
"""

import os
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path

from check_eric import read_turn
from check_memo import ACT, MODEL, ROOT, code_items, grade_model, untraced_figures

PLUGIN = ROOT / "plugin"
ASK = ("/ma-bid-pricing:adjust-large-claimants The yearly history files are case/inpatient_*.json in this "
       "folder. Write the memo as your reply.")
KILLERS = ("A2", "B4", "D1", "D2")


def write_memo(case: Path, out: Path) -> tuple[str, str, str]:
    """One fresh headless session; returns (memo, commands run, tool output received)."""
    with tempfile.TemporaryDirectory() as tmp:
        work, plugin = Path(tmp) / "work", Path(tmp) / "plugin"
        (work / "case").mkdir(parents=True)
        for f in case.glob("inpatient_*.json"):
            shutil.copy(f, work / "case")
        # A copy of the plugin without its sample data, so the only history in reach is this case's.
        shutil.copytree(PLUGIN, plugin, ignore=shutil.ignore_patterns("data", "use_cases", "__pycache__", "out"))
        env = {**os.environ, "CLAUDE_CODE_SUBAGENT_MODEL": MODEL}
        res = subprocess.run(
            ["claude", "-p", ASK, "--model", MODEL, "--plugin-dir", str(plugin), "--add-dir", str(plugin),
             "--allowedTools", "Bash(python3 *mabid.py*),Read,Skill", "--output-format", "stream-json", "--verbose"],
            check=False, cwd=work, env=env, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=900)
    log = out / "worker.jsonl"
    log.write_text(res.stdout)
    if res.returncode != 0:
        (out / "worker.err").write_text(res.stderr)
        sys.exit(f"claude failed, see {out}")
    commands, outputs, replies = read_turn(log)
    (out / "memo.md").write_text(replies)
    return replies, commands, outputs


def main(names: list[str]) -> int:
    cases = [ACT / "cases" / n for n in names] or sorted(p for p in (ACT / "cases").iterdir() if p.is_dir())
    logs = ROOT / f"ops/logs/worker-{MODEL}-{datetime.now():%m%d-%H%M%S}"
    print(f"model: {MODEL}")
    clean = {False: [0, 0], True: [0, 0]}  # held out? -> [no killer and 90% or more, cases]
    for case in cases:
        out = logs / case.name
        out.mkdir(parents=True)
        memo, _, outputs = write_memo(case, out)
        result = {**code_items(memo, case, outputs), **grade_model(out / "memo.md", case, out / "grade.json")}
        failed = sorted(i for i, passed in result.items() if not passed)
        killed = [i for i in failed if i in KILLERS]
        line = f"  {case.name}: {len(result) - len(failed)}/{len(result)}"
        line += "  -> to a human (killer failed)" if killed else ""
        held_out = "held_out: true" in (case / "key.yaml").read_text()
        clean[held_out][0] += not killed and len(result) - len(failed) >= 0.9 * len(result)
        clean[held_out][1] += 1
        if not held_out:
            line += f"  no: {', '.join(failed) or 'none'}"
            if bad := untraced_figures(memo, case, outputs):
                line += f"  figures not from the engine: {bad}"
        print(line)
    for held_out, name in ((False, "open"), (True, "held out")):
        ok, n = clean[held_out]
        if n:
            print(f"{name}: {ok}/{n} cases at 90% or more with no killer")
    print(f"logs in {logs.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
