"""Worksheet 1: project base-period experience to the contract year."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class CategoryExperience:
    util_per_1000: float  # annualized utilization per 1,000 members
    cost_per_unit: float  # average allowed cost per unit

    @property
    def pmpm(self) -> float:
        return self.util_per_1000 * self.cost_per_unit / 12_000


def project(
    base: CategoryExperience,
    years: float,
    util_trend: float,
    unit_cost_trend: float,
    util_adjustment: float = 1.0,
    unit_cost_adjustment: float = 1.0,
) -> CategoryExperience:
    """Apply annual trends for `years` plus one-off adjustment factors."""
    return CategoryExperience(
        util_per_1000=base.util_per_1000 * (1 + util_trend) ** years * util_adjustment,
        cost_per_unit=base.cost_per_unit * (1 + unit_cost_trend) ** years * unit_cost_adjustment,
    )
