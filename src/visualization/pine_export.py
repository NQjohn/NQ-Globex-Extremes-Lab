"""Export exact, private validation forecasts to the TradingView display bridge.

This is an output adapter, not a new model. Never reads the final test or emits
realized targets. The two fixed journal identities match the Pine metadata.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
JOURNALS = {
    "globex_open": "leaf_forest__path",
    "midnight": "leaf_forest__liquidity",
}


def forecast_line(row: dict) -> str:
    cutoff, end = (datetime.fromisoformat(row[k]) for k in ("cutoff", "end"))
    if cutoff.tzinfo is None or end.tzinfo is None or end <= cutoff:
        raise ValueError("Invalid forecast timestamps")
    if row["session"] >= "2025-01-01" or end.year >= 2025:
        raise ValueError("Final reserve is closed; export pre-2025 validation only")
    mode = row["mode"]
    if mode not in JOURNALS or row.get("feature_set") != JOURNALS[mode]:
        raise ValueError("Unsupported model identity")
    if not row["contract"].startswith("NQ") or len(row["contract"]) != 4:
        raise ValueError("Unexpected outright contract")
    # The validation window disambiguates single digit exchange years.
    year = 2020 + int(row["contract"][-1])
    if year > end.year + 1:
        year -= 10
    contract = row["contract"][:-1] + str(year)
    fields = ["A" if mode == "globex_open" else "B", str(int(cutoff.timestamp() * 1000)),
              str(int(end.timestamp() * 1000)), contract]
    if not row["valid"]:
        return ";".join(fields + [""] * 7 + ["missing"])
    anchor, atr, cap = (row[k] for k in ("anchor", "atr", "width_cap"))
    bounds = [*row["hod_zone"], *row["lod_zone"]]
    if not all(isinstance(v, (int, float)) and math.isfinite(v) and v > 0
               for v in (anchor, atr, cap, *bounds)) or cap != 50:
        raise ValueError("Invalid W1 forecast")
    if any(abs(v * 4 - round(v * 4)) > 1e-8 for v in bounds):
        raise ValueError("Forecast is not on the NQ tick grid")
    if any(not 0 <= hi - lo <= cap for lo, hi in (bounds[:2], bounds[2:])):
        raise ValueError("Invalid zone order or total width")
    return ";".join(fields + [str(v) for v in (anchor, atr, cap, *bounds)] + ["ok"])


def export(sessions: int = 60) -> dict:
    if not 1 <= sessions <= 250:
        raise ValueError("Export 1..250 sessions per publication")
    rows, sources = [], {}
    for mode, model in JOURNALS.items():
        path = ROOT / f"data/processed/EXP-20261124-012_{mode}_{model}_W1_journal.json"
        raw = path.read_bytes()
        journal = json.loads(raw)
        # Enforce the closed reserve even if a future file accidentally expands.
        if any(r["session"] >= "2025-01-01" for r in journal):
            raise ValueError("Journal crosses the final reserve")
        sources[str(path.relative_to(ROOT))] = hashlib.sha256(raw).hexdigest()
        rows.extend(journal[-sessions:])
    rows.sort(key=lambda r: (r["cutoff"], r["mode"]))
    payload = "\n".join(forecast_line(r) for r in rows)
    output = ROOT / "data/processed/tradingview_forecasts_v1.txt"
    output.write_text(payload, encoding="utf-8")
    template = (ROOT / "pine/NQ_Globex_Extremes_Predictor.pine").read_text(encoding="utf-8")
    # JSON string syntax is also valid for this ASCII Pine literal.
    generated = template.replace('input.text_area("",', f'input.text_area({json.dumps(payload)},', 1)
    (output.parent / "NQ_Globex_Extremes_Predictor_private.pine").write_text(generated, encoding="utf-8")
    manifest = {"viewer_version": "1.0.0", "experiment": "EXP-20261124-012",
                "width_model": "W1", "rows": len(rows), "sessions_per_publication": sessions,
                "first_session": min(r["session"] for r in rows),
                "last_session": max(r["session"] for r in rows),
                "sources": sources, "payload_sha256": hashlib.sha256(payload.encode()).hexdigest(),
                "pine_sha256": hashlib.sha256(generated.encode()).hexdigest(),
                "contains_outcomes": False, "final_test_opened": False}
    (ROOT / "data/manifests/TV_VIEWER_V1.json").write_text(json.dumps(manifest, indent=2) + "\n")
    return manifest


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--sessions", type=int, default=60)
    print(json.dumps(export(parser.parse_args().sessions), indent=2))
