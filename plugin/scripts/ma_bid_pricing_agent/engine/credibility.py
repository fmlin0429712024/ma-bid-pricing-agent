"""Worksheet 2: blend projected experience with a manual rate.

Uses the square-root (limited fluctuation) rule. Thresholds are parameters so
they can be aligned with the CMS guideline in the current bid instructions.
"""

from __future__ import annotations

import math


def credibility(member_months: float, full: float = 24_000, minimum: float = 1_000) -> float:
    if member_months < minimum:
        return 0.0
    return min(1.0, math.sqrt(member_months / full))


def blend(experience_pmpm: float, manual_pmpm: float, z: float) -> float:
    return z * experience_pmpm + (1 - z) * manual_pmpm
