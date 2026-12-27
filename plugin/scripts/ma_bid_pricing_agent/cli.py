"""Command line: `mabid price <input.json> [-o out.json]`."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .cases import ROOT as PLUGIN_ROOT
from .cases import load as load_case
from .cases import run_case
from .engine.ibnr import completion
from .engine.scenario import apply_overrides, compare, locked, to_markdown
from .pipeline import run, run_file

DEV_ONLY = "'{}' is a developer command: run it from a clone of the repo after `pip install -e .`"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="mabid")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("price", help="price a plan from an input JSON")
    p.add_argument("input")
    p.add_argument("-o", "--output")
    i = sub.add_parser("ibnr", help="completion factor from a paid-claims triangle JSON")
    i.add_argument("triangle")
    t = sub.add_parser("trend", help="inpatient trend (price and use) from yearly history files")
    t.add_argument("history", nargs="+")
    t.add_argument("--from", dest="start", type=int, help="first year to use (e.g. leave out a COVID year)")
    t.add_argument("--to-year", type=int, default=2027)
    t.add_argument("--json", action="store_true")
    lc = sub.add_parser("large-claims", help="take large claimants out of the base year, put an average back")
    lc.add_argument("history", nargs="+")
    lc.add_argument("--threshold", type=float, default=250000)
    lc.add_argument("--json", action="store_true")
    s = sub.add_parser("scenario", help="compare what-if scenarios against the base")
    s.add_argument("input")
    s.add_argument("--set", dest="sets", action="append", default=[], metavar="NAME:PATH=VALUE",
                   help="e.g. 'trend+1%%:projection.trends.default.unit_cost=+0.01' (repeatable)")
    s.add_argument("--json", action="store_true", help="print JSON instead of a table")
    s.add_argument("--trend", type=float, metavar="POINTS",
                   help="medical trend N points higher: unit cost, every category that has its own trend")
    s.add_argument("--locked", action="store_true",
                   help="costs move after filing: bid and benefits stay, show the margin")
    c = sub.add_parser("case", help="run a use case end to end (and publish if a template is given)")
    c.add_argument("case", nargs="+")
    c.add_argument("-o", "--outdir", default="out")
    c.add_argument("--template", help="CMS MA BPT .xlsm to publish into (e.g. reference/cms/BPT2027MA.xlsm)")
    c.add_argument("--pd-template", help="CMS PD BPT .xlsm (e.g. reference/cms/BPT2027PD.xlsm)")
    pb = sub.add_parser("publish", help="write a priced input into a copy of the CMS MA BPT")
    pb.add_argument("input")
    pb.add_argument("--template", required=True)
    pb.add_argument("-o", "--output", required=True)
    ev = sub.add_parser("eval", help="run the scoreboard (code-graded eval cases)")
    ev.add_argument("--gate", action="store_true", help="fail if any segment drops vs evals/baseline.json")
    ev.add_argument("--no-held-out", action="store_true", help="skip held-out cases (while iterating)")
    ev.add_argument("--record", action="store_true",
                    help="save results for this version and refresh evals/scoreboard.md (release time)")
    sub.add_parser("simulate", help="run the simulated users; append to ops/runs.jsonl")
    sub.add_parser("decide", help="check hypotheses against the scoreboard; suggest continue/pivot/kill")
    a = ap.parse_args(argv)

    if a.cmd in ("eval", "simulate", "decide"):
        try:  # the scoreboard and simulated users live in the repo, never in the plugin
            from mabid_dev.evals import EVALS, evaluate, gate, scoreboard_markdown
            from mabid_dev.pdlc import simulate, suggest
        except ImportError:
            sys.stderr.write(DEV_ONLY.format(a.cmd) + "\n")
            return 2
    if a.cmd in ("case", "publish"):
        needs_excel = a.cmd == "publish" or a.template or a.pd_template
        if needs_excel:
            try:  # Excel output is optional: pricing itself needs only the standard library
                from .publish import publish, publish_pd
            except ImportError:
                sys.stderr.write("Publishing into the CMS BPT needs openpyxl: pip install openpyxl\n")
                return 2

    if a.cmd == "eval":
        rep = evaluate(include_held_out=not a.no_held_out)
        s = rep["score"]
        for r in rep["results"]:
            tag = " (held-out)" if r["held_out"] else ""
            sys.stdout.write(f"[{'PASS' if r['passed'] else 'FAIL'}] {r['segment']:6} {r['id']}{tag}\n")
        segs = ", ".join(f"{k} {v['passed']}/{v['total']}" for k, v in s["by_segment"].items())
        sys.stdout.write(f"score: {s['overall']['passed']}/{s['overall']['total']} ({segs})\n")
        if a.record:
            (EVALS / "results").mkdir(exist_ok=True)
            (EVALS / "results" / f"v{rep['version']}.json").write_text(json.dumps(rep, indent=1) + "\n")
            (EVALS / "baseline.json").write_text(json.dumps({"version": rep["version"],
                                                            "score": s}, indent=1) + "\n")
            (EVALS / "scoreboard.md").write_text(scoreboard_markdown())
            sys.stdout.write(f"recorded v{rep['version']}; baseline and scoreboard updated\n")
        if a.gate:
            problems = gate(rep)
            for p in problems:
                sys.stdout.write(f"GATE: {p}\n")
            if problems or not all(r["passed"] for r in rep["results"]):
                return 1
        return 0
    if a.cmd == "simulate":
        sys.stdout.write(json.dumps(simulate(), indent=2) + "\n")
        return 0
    if a.cmd == "decide":
        for d in suggest(evaluate()):
            v = "n/a" if d["value"] is None else f"{d['value']:.0%}"
            sys.stdout.write(f"{d['id']:15} {v:>5}  pass {d['pass']:.0%} / kill {d['kill']:.0%}"
                             f"  -> {d['suggestion']}\n")
        sys.stdout.write("Suggestions only. Write the decision in docs/decisions.md.\n")
        return 0

    if a.cmd == "case":
        failed = 0
        for path in a.case:
            case = load_case(path)
            res = run_case(case)
            out = Path(a.outdir) / case["id"]
            out.mkdir(parents=True, exist_ok=True)
            (out / "bid_package.json").write_text(json.dumps(res["package"], indent=2) + "\n")
            mark = "PASS" if res["passed"] else "FAIL"
            sys.stdout.write(f"[{mark}] {case['id']}: {case['title']}\n")
            for ch in res["checks"]:
                sys.stdout.write(f"   {'ok ' if ch['passed'] else 'BAD'} {ch['check']} = {ch['value']}\n")
            if res["passed"] and (a.template or a.pd_template):
                inp = apply_overrides(json.loads((PLUGIN_ROOT / case["input"]).read_text()),
                                      case.get("overrides", []))
                targets = [(a.template, publish), (a.pd_template, publish_pd)]
                for tpl, fn in targets:
                    if not tpl or (fn is publish_pd and not res["package"].get("part_d_bid")):
                        continue
                    info = fn(inp, res["package"], tpl, out / f"{case['id']}_{Path(tpl).name}")
                    sys.stdout.write(f"   -> {info['output']} ({info['cells_written']} cells)\n")
            failed += not res["passed"]
        return 1 if failed else 0
    if a.cmd == "publish":
        inp = json.loads(Path(a.input).read_text())
        info = publish(inp, run(inp), a.template, a.output)
        sys.stdout.write(json.dumps(info) + "\n")
        return 0

    if a.cmd == "ibnr":
        doc = json.loads(Path(a.triangle).read_text())
        res = completion(doc["cumulative_paid"], doc.get("base_period_months"))
        sys.stdout.write(json.dumps(res, indent=2) + "\n")
        return 0
    if a.cmd == "large-claims":
        from .engine.large_claims import pool
        from .engine.large_claims import table as lc_table
        res = pool([json.loads(Path(f).read_text()) for f in a.history], a.threshold)
        sys.stdout.write((json.dumps(res, indent=2) if a.json else lc_table(res)) + "\n")
        return 0
    if a.cmd == "trend":
        from .engine.trend import derive, table
        res = derive([json.loads(Path(f).read_text()) for f in a.history], a.start, a.to_year)
        sys.stdout.write((json.dumps(res, indent=2) if a.json else table(res)) + "\n")
        return 0
    if a.cmd == "scenario":
        scen: dict[str, list[str]] = {}
        for spec in a.sets:
            name, _, override = spec.partition(":")
            scen.setdefault(name, []).append(override)
        inp = json.loads(Path(a.input).read_text())
        if a.trend is not None:  # one definition of "trend is N points higher", kept in code
            scen[f"trend{a.trend:+g}pt"] = [f"projection.trends.{k}.unit_cost={a.trend / 100:+}"
                                            for k in inp["projection"]["trends"]]
        fn = locked if a.locked else compare
        table = fn(inp, scen)
        sys.stdout.write((json.dumps(table, indent=2) if a.json else to_markdown(table)) + "\n")
        return 0

    pkg = run_file(a.input)
    text = json.dumps(pkg, indent=2)
    if a.output:
        Path(a.output).write_text(text + "\n")
    else:
        sys.stdout.write(text + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
