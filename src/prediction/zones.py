from decimal import Decimal, ROUND_FLOOR
from math import isfinite


def width(model, price, current_atr=None, reference_atr=None, alpha=1., beta=1.):
    if not isfinite(price) or price <= 0:
        raise ValueError("Invalid reference price")
    if model == "W1":
        return 50.
    if model == "W2":
        return 50. * price / 27000.
    if model not in {"W3", "W4", "W5"}:
        raise ValueError("Unknown width model")
    if any(v is None or not isfinite(v) or v <= 0 for v in (current_atr, reference_atr)):
        raise ValueError("Real positive ATR reference required")
    if model in {"W3", "W4"}:
        return 50. * current_atr / reference_atr
    return 50. * (price / 27000.) ** alpha * ((current_atr / price) / (reference_atr / 27000.)) ** beta


def zone(center, cap, tick=.25):
    """Maximal tick-grid width <= cap; nearest grid-aligned center."""
    if not all(isfinite(x) for x in (center, cap, tick)) or cap < 0 or tick <= 0:
        raise ValueError("Invalid zone")
    c, w, t = map(lambda v: Decimal(str(v)), (center, cap, tick))
    n = (w / t).to_integral_value(rounding=ROUND_FLOOR)
    lo = ((c / t - n / 2) + Decimal('.5')).to_integral_value(rounding=ROUND_FLOOR) * t
    return float(lo), float(lo + n * t)
