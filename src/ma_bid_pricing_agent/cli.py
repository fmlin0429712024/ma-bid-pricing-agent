"""Command line: `mabid price <input.json> [-o out.json]`."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .engine.ibnr import completion
from .engine.scenario import compare, to_markdown
from .pipeline import run_file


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
    a = ap.parse_args(argv)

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
