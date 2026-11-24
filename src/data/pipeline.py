import hashlib
import json
from pathlib import Path
import numpy as np
import pandas as pd


def load_bars(path, minutes=1):
    """Canonical UTC bar-open timestamps. No silent deduplication or filling."""
    df = pd.read_csv(path)
    required = {"timestamp", "open", "high", "low", "close", "volume", "contract"}
    if not required <= set(df):
        raise ValueError(f"Missing columns: {required - set(df)}")
    if minutes < 1 or minutes > 240:
        raise ValueError("Use intraday bars of 1..240 minutes")
    if not df.timestamp.astype(str).str.contains(r"Z$|[+-]\d\d:\d\d$", regex=True).all():
        raise ValueError("Explicit timezone required")
    df["timestamp"] = pd.to_datetime(df.timestamp, utc=True)
    if df.contract.isna().any() or df.duplicated(["timestamp", "contract"]).any():
        raise ValueError("Missing contract or duplicate bars")
    for col in ["open", "high", "low", "close", "volume"]:
        df[col] = pd.to_numeric(df[col], errors="raise")
        if not np.isfinite(df[col]).all():
            raise ValueError("Non-finite market data")
    if ((df.low > df[["open", "close"]].min(axis=1)) |
        (df.high < df[["open", "close"]].max(axis=1)) |
        (df.high < df.low) | (df.volume < 0) | (df.low <= 0)).any():
        raise ValueError("Invalid OHLCV")
    df["bar_end"] = df.timestamp + pd.Timedelta(minutes=minutes)
    df["available_at"] = df.bar_end
    if "received_at" in df:
        if not df.received_at.astype(str).str.contains(r"Z$|[+-]\d\d:\d\d$", regex=True).all():
            raise ValueError("Explicit received_at timezone required")
        received = pd.to_datetime(df.received_at, utc=True)
        df["available_at"] = pd.concat([df.available_at, received], axis=1).max(axis=1)
    return df.sort_values(["timestamp", "contract"]).reset_index(drop=True)


def load_schedule(path):
    """One row per continuous OPEN segment, allowing pauses and early closes.

    Explicit calendar is required: a generic weekday heuristic is not CME validation.
    """
    schedule = pd.read_csv(path)
    required = {"session", "start", "end", "source_url", "verified"}
    if not required <= set(schedule):
        raise ValueError("Explicit verified CME schedule required")
    if not schedule.verified.astype(str).str.lower().isin(["true", "1"]).all():
        raise ValueError("Unverified calendar")
    if schedule.source_url.isna().any():
        raise ValueError("Calendar source required")
    for col in ["start", "end"]:
        if not schedule[col].astype(str).str.contains(r"Z$|[+-]\d\d:\d\d$", regex=True).all():
            raise ValueError("Calendar timezone required")
        schedule[col] = pd.to_datetime(schedule[col], utc=True)
    schedule = schedule.sort_values("start").reset_index(drop=True)
    if (schedule.end <= schedule.start).any() or (schedule.start.iloc[1:].reset_index(drop=True) < schedule.end.iloc[:-1].reset_index(drop=True)).any():
        raise ValueError("Overlapping or invalid calendar segments")
    return schedule


def session_bounds(session):
    """Nominal boundaries only, for DST tests; not an exchange holiday calendar."""
    d = pd.Timestamp(session).date()
    start = pd.Timestamp(f"{d} 18:00", tz="America/New_York") - pd.DateOffset(days=1)
    end = pd.Timestamp(f"{d} 17:00", tz="America/New_York")
    return start.tz_convert("UTC"), end.tz_convert("UTC")


def assign_sessions(bars, schedule):
    out = bars.copy()
    out["session"] = None
    for row in schedule.itertuples():
        physical_end = out.bar_end if "bar_end" in out else out.available_at
        mask = (out.timestamp >= row.start) & (physical_end <= row.end)
        out.loc[mask, "session"] = str(row.session)
    return out


def daily_sessions(bars, schedule, minutes=1):
    """Retain every calendar session, visibly flag gaps instead of hiding days."""
    tagged = assign_sessions(bars, schedule)
    rows = []
    step = pd.Timedelta(minutes=minutes)
    for sid, segments in schedule.groupby("session", sort=True):
        b = tagged[tagged.session == str(sid)].sort_values("timestamp")
        expected = pd.DatetimeIndex([])
        for seg in segments.itertuples():
            expected = expected.union(pd.date_range(seg.start, seg.end - step, freq=step))
        actual = pd.DatetimeIndex(b.timestamp)
        complete = len(b) > 0 and b.contract.nunique() == 1 and len(expected.difference(actual)) == 0 and len(actual.difference(expected)) == 0 and not actual.duplicated().any()
        rows.append(dict(session=str(sid), start=segments.start.min(), end=segments.end.max(),
                         open=b.open.iloc[0] if len(b) else np.nan,
                         high=b.high.max(), low=b.low.min(),
                         close=b.close.iloc[-1] if len(b) else np.nan,
                         volume=b.volume.sum(), contract=b.contract.iloc[0] if len(b) else None,
                         complete=bool(complete), missing_bars=len(expected.difference(actual))))
    return pd.DataFrame(rows), tagged


def manifest(path, metadata):
    return {**metadata, "sha256": hashlib.sha256(Path(path).read_bytes()).hexdigest(),
            "file": Path(path).name, "bytes": Path(path).stat().st_size}


def write_manifest(path, output, metadata):
    Path(output).write_text(json.dumps(manifest(path, metadata), indent=2) + "\n", encoding="utf-8")
