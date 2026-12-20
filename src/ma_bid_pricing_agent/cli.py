"""Command line: `mabid price <input.json> [-o out.json]`."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .pipeline import run_file


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="mabid")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("price", help="price a plan from an input JSON")
    p.add_argument("input")
    p.add_argument("-o", "--output")
    a = ap.parse_args(argv)
    pkg = run_file(a.input)
    text = json.dumps(pkg, indent=2)
    if a.output:
        Path(a.output).write_text(text + "\n")
    else:
        sys.stdout.write(text + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
