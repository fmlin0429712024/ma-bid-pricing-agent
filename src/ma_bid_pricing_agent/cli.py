"""Command line: `mabid price <input.json> [-o out.json]`."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .cases import load as load_case
from .cases import run_case
from .engine.ibnr import completion
from .engine.scenario import apply_overrides, compare, to_markdown
from .pipeline import run, run_file
from .publish import publish, publish_pd


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="mabid")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("price", help="price a plan from an input JSON")
    p.add_argument("input")
    p.add_argument("-o", "--output")
    i = sub.add_parser("ibnr", help="completion factor from a paid-claims triangle JSON")
    i.add_argument("triangle")
    s = sub.add_parser("scenario", help="compare what-if scenarios against the base")
    s.add_argument("input")
    s.add_argument("--set", dest="sets", action="append", default=[], metavar="NAME:PATH=VALUE",
                   help="e.g. 'trend+1%%:projection.trends.default.unit_cost=+0.01' (repeatable)")
    s.add_argument("--json", action="store_true", help="print JSON instead of a table")
    c = sub.add_parser("case", help="run a use case end to end (and publish if a template is given)")
    c.add_argument("case", nargs="+")
    c.add_argument("-o", "--outdir", default="out")
    c.add_argument("--template", help="CMS MA BPT .xlsm to publish into (e.g. reference/cms/BPT2027MA.xlsm)")
    c.add_argument("--pd-template", help="CMS PD BPT .xlsm (e.g. reference/cms/BPT2027PD.xlsm)")
    pb = sub.add_parser("publish", help="write a priced input into a copy of the CMS MA BPT")
    pb.add_argument("input")
    pb.add_argument("--template", required=True)
    pb.add_argument("-o", "--output", required=True)
    a = ap.parse_args(argv)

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
                inp = apply_overrides(json.loads(Path(case["input"]).read_text()),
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
    if a.cmd == "scenario":
        scen: dict[str, list[str]] = {}
        for spec in a.sets:
            name, _, override = spec.partition(":")
            scen.setdefault(name, []).append(override)
        table = compare(json.loads(Path(a.input).read_text()), scen)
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
