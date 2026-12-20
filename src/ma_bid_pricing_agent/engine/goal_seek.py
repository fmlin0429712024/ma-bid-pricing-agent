"""Generic goal seek (bisection) - the replacement for Excel's Goal Seek macro."""

from __future__ import annotations

from collections.abc import Callable


class GoalSeekError(ValueError):
    pass


def goal_seek(
    f: Callable[[float], float],
    target: float,
    lo: float,
    hi: float,
    tol: float = 1e-6,
    max_iter: int = 200,
) -> tuple[float, int]:
    """Find x in [lo, hi] with f(x) == target. Returns (x, iterations)."""
    g_lo, g_hi = f(lo) - target, f(hi) - target
    if g_lo == 0:
        return lo, 0
    if g_hi == 0:
        return hi, 0
    if g_lo * g_hi > 0:
        raise GoalSeekError(f"target {target} not bracketed by f({lo})={g_lo + target:.4f}, "
                            f"f({hi})={g_hi + target:.4f}")
    for i in range(1, max_iter + 1):
        mid = (lo + hi) / 2
        g_mid = f(mid) - target
        if abs(g_mid) < tol or (hi - lo) / 2 < tol:
            return mid, i
        if g_lo * g_mid < 0:
            hi = mid
        else:
            lo, g_lo = mid, g_mid
    raise GoalSeekError("did not converge")
