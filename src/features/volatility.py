import numpy as np
import pandas as pd


def true_range(daily: pd.DataFrame) -> pd.Series:
    """TR on same-contract daily bars; refuse unadjusted roll gaps."""
    if "contract" in daily and daily.contract.nunique() > 1:
        raise ValueError("Compute TR per contract or supply audited adjusted history")
    prev = daily.close.shift(1)
    return pd.concat([daily.high - daily.low, (daily.high - prev).abs(),
                      (daily.low - prev).abs()], axis=1).max(axis=1)


def atr(daily: pd.DataFrame, period: int = 14, method: str = "wilder") -> pd.Series:
    if period < 1 or method not in {"wilder", "sma"}:
        raise ValueError("Invalid ATR definition")
    tr = true_range(daily)
    if method == "sma":
        return tr.rolling(period, min_periods=period).mean()
    out = pd.Series(np.nan, index=daily.index, dtype=float)
    if len(tr) >= period:
        out.iloc[period - 1] = tr.iloc[:period].mean()
        for i in range(period, len(tr)):
            out.iloc[i] = (out.iloc[i - 1] * (period - 1) + tr.iloc[i]) / period
    return out
