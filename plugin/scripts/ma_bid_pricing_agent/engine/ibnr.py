"""IBNR via chain ladder: how complete is the base-period claims data?

Claims incurred late in the base year are not all paid by the data cut-off
("paid through" date). The chain ladder estimates how much is still to come,
expressed as a completion factor (paid-to-date / ultimate). BPT Worksheet 1
asks for exactly this factor.

Triangle layout: rows = incurred month, columns = months of development (lag 0, 1, 2, ...),
values = cumulative paid claims. Later incurred months have fewer columns.
"""

from __future__ import annotations


def development_factors(triangle: list[list[float]]) -> list[float]:
    """Volume-weighted age-to-age factors f_k = sum C[i][k+1] / sum C[i][k]."""
    width = max(len(r) for r in triangle)
    factors = []
    for k in range(width - 1):
        rows = [r for r in triangle if len(r) > k + 1]
        num = sum(r[k + 1] for r in rows)
        den = sum(r[k] for r in rows)
        factors.append(num / den if den else 1.0)
    return factors


def ultimates(triangle: list[list[float]]) -> list[float]:
    f = development_factors(triangle)
    out = []
    for row in triangle:
        u = row[-1]
        for k in range(len(row) - 1, len(f)):
            u *= f[k]
        out.append(u)
    return out


def completion(triangle: list[list[float]], base_rows: int | None = None) -> dict:
    """Summary for the base period: paid, ultimate, IBNR and completion factor.

    Development factors use the whole triangle (older months show the payment
    pattern); the summary covers only the last `base_rows` incurred months
    (the base period), or all rows if None.
    """
    ult_all = ultimates(triangle)
    rows = slice(-base_rows, None) if base_rows else slice(None)
    paid = sum(r[-1] for r in triangle[rows])
    ult = sum(ult_all[rows])
    return {
        "paid_to_date": round(paid, 2),
        "ultimate": round(ult, 2),
        "ibnr": round(ult - paid, 2),
        "completion_factor": round(paid / ult, 6),
        "development_factors": [round(x, 6) for x in development_factors(triangle)],
    }
