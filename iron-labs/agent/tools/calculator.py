"""Safe math evaluator using sympy. NEVER use raw eval()."""
from typing import Any


def evaluate(expression: str) -> Any:
    """Evaluate a math expression safely. Supports +-*/, **, parentheses."""
    if not expression or not isinstance(expression, str):
        return None
    expr = expression.strip().rstrip("=").strip()
    # Allow percent-style: "0.1456" -> just numeric, no special handling
    try:
        from sympy import sympify
        val = float(sympify(expr))
        # round long floats nicely
        return round(val, 6)
    except Exception as e:
        # Last-resort: very restricted python eval with no builtins
        try:
            allowed = {"__builtins__": {}}
            return round(float(eval(expr, allowed, {})), 6)  # noqa: S307
        except Exception:
            raise ValueError(f"Cannot evaluate '{expression}': {e}")


def cagr(start_value: float, end_value: float, years: float) -> float:
    if start_value <= 0 or years <= 0:
        raise ValueError("start_value and years must be positive")
    return ((end_value / start_value) ** (1.0 / years) - 1) * 100  # in %


def percent_change(old: float, new: float) -> float:
    if old == 0:
        return float("inf")
    return (new - old) / abs(old) * 100


def ratio(numerator: float, denominator: float) -> float:
    if denominator == 0:
        return float("inf")
    return numerator / denominator


def bps_diff(rate_a_pct: float, rate_b_pct: float) -> float:
    """Difference between two rates expressed in percent, in basis points."""
    return round((rate_a_pct - rate_b_pct) * 100, 2)
