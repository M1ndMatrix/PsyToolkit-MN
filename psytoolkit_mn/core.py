"""Explicit missing-data rules and conventional descriptive statistics.

No clinical thresholds, proprietary scoring keys, or normative claims.
"""
from __future__ import annotations

import math
import statistics
from collections.abc import Sequence


def number(value: str | float | None) -> float | None:
    """Empty input is missing; malformed/nonfinite input is an error."""
    if value is None or isinstance(value, str) and not value.strip():
        return None
    try:
        x = float(value)
    except (ValueError, TypeError) as exc:
        raise ValueError("Expected a finite numeric value or blank") from exc
    if not math.isfinite(x):
        raise ValueError("Expected a finite numeric value")
    return x


def describe(values: Sequence[float | None]) -> dict:
    clean = [number(v) for v in values]
    data = [v for v in clean if v is not None]
    n = len(data)
    return {
        "n": n, "missing": len(clean) - n,
        "mean": statistics.mean(data) if n else None,
        "median": statistics.median(data) if n else None,
        "sample_sd": statistics.stdev(data) if n >= 2 else None,
        "minimum": min(data) if n else None,
        "maximum": max(data) if n else None,
    }


def _limits(low: float, high: float) -> None:
    if number(low) is None or number(high) is None or low >= high:
        raise ValueError("Scale minimum must be smaller than maximum")


def reverse_score(value: float | None, low: float, high: float) -> float | None:
    _limits(low, high)
    x = number(value)
    if x is None:
        return None
    if not low <= x <= high:
        raise ValueError("Item outside declared scale bounds")
    return low + high - x


def score_row(items: Sequence[float | None], low: float, high: float,
              reversed_indices: Sequence[int] = (), min_answered: int | None = None) -> dict:
    """Return explicit observed sum and mean; never impute a missing item."""
    _limits(low, high)
    k = len(items)
    if not k:
        raise ValueError("Select at least one item")
    threshold = k if min_answered is None else min_answered
    if not isinstance(threshold, int) or not 1 <= threshold <= k:
        raise ValueError("min_answered must be between 1 and the number of items")
    rev = set(reversed_indices)
    if any(not isinstance(i, int) or not 0 <= i < k for i in rev):
        raise ValueError("Reverse index outside selected items")
    scored = []
    for i, raw in enumerate(items):
        x = number(raw)
        if x is not None and not low <= x <= high:
            raise ValueError(f"Item {i + 1} outside declared scale bounds")
        scored.append(reverse_score(x, low, high) if i in rev else x)
    observed = [x for x in scored if x is not None]
    n = len(observed)
    eligible = n >= threshold
    return {
        "items_scored": scored, "answered": n, "missing": k - n,
        "eligible": eligible,
        "observed_sum": math.fsum(observed) if eligible else None,
        "mean": statistics.mean(observed) if eligible else None,
        "complete_sum": math.fsum(observed) if n == k else None,
    }


def cronbach_alpha(rows: Sequence[Sequence[float | None]]) -> dict:
    """Unstandardized alpha, listwise deletion, sample variances."""
    if not rows:
        raise ValueError("No rows")
    k = len(rows[0])
    if k < 2 or any(len(r) != k for r in rows):
        raise ValueError("Rows must have an equal number of at least two items")
    converted = [[number(x) for x in r] for r in rows]
    complete = [r for r in converted if all(x is not None for x in r)]
    n = len(complete)
    alpha = None
    if n >= 2:
        total_var = statistics.variance([math.fsum(r) for r in complete])
        if total_var > 0:
            item_var = math.fsum(statistics.variance(col) for col in zip(*complete))
            alpha = k / (k - 1) * (1 - item_var / total_var)
    return {"alpha": alpha, "items": k, "complete_n": n, "excluded_n": len(rows) - n}


def pearson(x: Sequence[float | None], y: Sequence[float | None]) -> dict:
    if len(x) != len(y):
        raise ValueError("Vectors must have equal length")
    vals = [(number(a), number(b)) for a, b in zip(x, y)]
    pairs = [(a, b) for a, b in vals if a is not None and b is not None]
    r = None
    if len(pairs) >= 2:
        a, b = zip(*pairs)
        if min(a) != max(a) and min(b) != max(b):
            r = statistics.correlation(a, b)
    return {"r": r, "paired_n": len(pairs), "excluded_n": len(vals) - len(pairs)}


def paired_change(before: Sequence[float | None], after: Sequence[float | None]) -> dict:
    """Matched-pair change, with dz based on the sample SD of differences."""
    if len(before) != len(after):
        raise ValueError("Vectors must have equal length")
    vals = [(number(a), number(b)) for a, b in zip(before, after)]
    pairs = [(a, b) for a, b in vals if a is not None and b is not None]
    differences = [b - a for a, b in pairs]
    result = describe(differences)
    sd = result["sample_sd"]
    return {
        "paired_n": len(pairs), "excluded_n": len(vals) - len(pairs),
        "before_mean": statistics.mean(a for a, _ in pairs) if pairs else None,
        "after_mean": statistics.mean(b for _, b in pairs) if pairs else None,
        "mean_change": result["mean"], "sd_change": sd,
        "cohen_dz": result["mean"] / sd if sd else None,
        "interpretation": "Observed change is not evidence of causation by itself.",
    }


def reliable_change(before: float, after: float, sem_before: float, sem_after: float) -> dict:
    """Illustrative 95% reliable-change calculation, assuming independent errors."""
    inp = [number(v) for v in (before, after, sem_before, sem_after)]
    if any(v is None for v in inp) or min(inp[2:]) <= 0:
        raise ValueError("Scores must be finite and both SEM values positive")
    a, b, s1, s2 = inp
    change = b - a
    se = math.hypot(s1, s2)
    threshold = 1.959963984540054 * se
    return {"change": change, "se_difference": se, "threshold_95": threshold,
            "index": change / se, "exceeds_threshold": abs(change) > threshold,
            "assumptions": "Comparable metric, independent errors; no practice-effect correction."}
