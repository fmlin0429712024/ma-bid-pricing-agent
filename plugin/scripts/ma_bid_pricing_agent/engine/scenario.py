"""Scenario & sensitivity: change assumptions, rerun, compare side by side.

An override is "dotted.path=value". Prefix the value with + or - to add to the
current number instead of replacing it, e.g. projection.trends.default.unit_cost=+0.01.
A JSON value sets a whole object, e.g. part_d.drug_classes.new_drug={"scripts_per_1000": ...}.
"""

from __future__ import annotations

import copy
import json

from ..pipeline import run

#: Headline metrics a business leader cares about, as (label, path into the bid package).
KPIS: list[tuple[str, tuple[str, ...]]] = [
    ("Net medical PMPM", ("ma_bid", "worksheet_4_revenue_requirement", "net_medical_pmpm")),
    ("Revenue requirement PMPM",
     ("ma_bid", "worksheet_4_revenue_requirement", "total_revenue_requirement_pmpm")),
    ("A/B bid PMPM", ("ma_bid", "worksheet_5_benchmark", "plan_ab_bid_pmpm")),
    ("Plan benchmark PMPM", ("ma_bid", "worksheet_5_benchmark", "plan_ab_benchmark_pmpm")),
    ("Rebate PMPM", ("ma_bid", "worksheet_5_benchmark", "rebate_pmpm")),
    ("Member cost share %", ("ma_bid", "worksheet_3_cost_sharing", "member_cost_share_pct")),
    ("Total MA premium", ("ma_bid", "worksheet_6_summary", "total_ma_premium")),
    ("MA+PD margin %", ("ma_pd_combined_margin", "margin_pct")),
]


def parse_override(spec: str) -> tuple[list[str], str]:
    path, _, value = spec.partition("=")
    if not value:
        raise ValueError(f"override must look like path=value, got {spec!r}")
    return path.strip().split("."), value.strip()


def apply_overrides(inp: dict, overrides: list[str]) -> dict:
    out = copy.deepcopy(inp)
    for spec in overrides:
        keys, raw = parse_override(spec)
        node = out
        for k in keys[:-1]:
            node = node.setdefault(k, {})
        leaf = keys[-1]
        if raw[0] in "+-" and isinstance(node.get(leaf), int | float):
            node[leaf] = node[leaf] + float(raw)
        else:
            try:  # numbers, and JSON objects (e.g. a whole new drug class)
                node[leaf] = json.loads(raw)
            except ValueError:
                node[leaf] = raw
    return out


def _get(pkg: dict, path: tuple[str, ...]):
    for k in path:
        if pkg is None:
            return None
        pkg = pkg.get(k)
    return pkg


def compare(inp: dict, scenarios: dict[str, list[str]]) -> dict:
    """Run base + each named scenario. Returns {kpi: {scenario: value}}."""
    runs = {"base": run(inp)}
    for name, overrides in scenarios.items():
        runs[name] = run(apply_overrides(inp, overrides))
    return {label: {n: _get(pkg, path) for n, pkg in runs.items()} for label, path in KPIS}


def to_markdown(table: dict) -> str:
    names = list(next(iter(table.values())).keys())
    lines = ["| Metric | " + " | ".join(names) + " |",
             "|---|" + "---:|" * len(names)]
    for label, vals in table.items():
        cells = []
        for n in names:
            v = vals[n]
            if v is None:
                cells.append("-")
            elif "%" in label:
                cells.append(f"{v * 100:.2f}%")
            else:
                cells.append(f"{v:,.2f}")
        lines.append(f"| {label} | " + " | ".join(cells) + " |")
    return "\n".join(lines)
