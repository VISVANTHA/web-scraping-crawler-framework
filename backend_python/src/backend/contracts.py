"""Contract-annotated helpers for CrossHair (quality/tool-10)."""

from __future__ import annotations


def clamp_score(value: int, low: int = 0, high: int = 100) -> int:
    """Return value clamped into [low, high].

    pre: low <= high
    post: low <= __return__ <= high
    """
    if value < low:
        return low
    if value > high:
        return high
    return value


def safe_ratio(numerator: int, denominator: int) -> float:
    """Return numerator/denominator, or 0.0 when denominator is 0.

    post: __return__ >= 0.0
    """
    if denominator == 0:
        return 0.0
    result = numerator / denominator
    return result if result >= 0.0 else 0.0
