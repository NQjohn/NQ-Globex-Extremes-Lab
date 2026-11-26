"""Independent prior-extrema source reconstruction and matched Scott replay.

Source-only mode is runnable before scores. Real inputs are read only by main,
after an explicit source freeze is supplied. No production clock helper is used.
Forest fitting is shared; vectors, weights, grids and CDF arithmetic are audited.
"""
from __future__ import annotations
import argparse
import copy
import hashlib
import json
import math
from pathlib import Path
import re
import sys

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
ROOT = Path(__file__).resolve().parents[1]
EXP = "EXP-20261126-059"
FIELDS = ["prior_extrema_clock_available", "prior_extrema_clock_high_phase", "prior_extrema_clock_low_phase"]
SOURCE_COLUMNS = ["timestamp", "available_at", "contract", "open", "high", "low", "close"]
FENCE = pd.Timestamp("2025-01-01T00:00Z")
PREFIX = "prior_extrema_clock_"


def read(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8"))


def sha(name):
    with (ROOT / name).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def stamp(value):
    result = pd.Timestamp(value)
    if pd.isna(result) or result.tzinfo is None:
        raise ValueError("Aware complete temporal metadata required")
    return result


def utc_ns(values):
    index = pd.DatetimeIndex(values)
    if index.tz is None or index.isna().any():
        raise ValueError("Aware complete grid instants required")
    return index.tz_convert("UTC").as_unit("ns").asi8


def independent_grid(calendar):
    """Build exact active slots directly from frozen calendar segments."""
    slots = []
    previous = None
    for left, right in sorted(calendar["segments"], key=lambda pair: stamp(pair[0])):
        left, right = stamp(left), stamp(right)
        if right <= left or (right - left) % pd.Timedelta(minutes=5):
            raise ValueError("Invalid active calendar segment")
        if previous is not None and left < previous:
            raise ValueError("Overlapping calendar segments")
        slots.extend(pd.date_range(left, right, freq="5min", inclusive="left"))
        previous = right
    return pd.DatetimeIndex(slots) if slots else pd.DatetimeIndex([], tz="UTC")


def fenced_source(path, factory=pq.ParquetFile):
    """Footer-only gate precedes the sole explicit seven-column decoding call."""
    source = factory(path)
    schema = source.schema_arrow
    if not set(SOURCE_COLUMNS).issubset(schema.names):
        raise ValueError("Missing source allowlist columns")
    for field_name in ("timestamp", "available_at"):
        field = schema.field(field_name)
        if not pa.types.is_timestamp(field.type) or field.type.tz is None:
            raise ValueError("Aware timestamp schema required")
        index = schema.names.index(field_name)
        for i in range(source.num_row_groups):
            statistics = source.metadata.row_group(i).column(index).statistics
            if statistics is None or not statistics.has_min_max or statistics.null_count != 0:
                raise ValueError("Complete non-null footer extrema required")
            minimum, maximum = stamp(statistics.min), stamp(statistics.max)
            if maximum >= FENCE or minimum >= FENCE or minimum > maximum:
                raise ValueError("Reserve fenced before decoding")
    frame = source.read(columns=SOURCE_COLUMNS).to_pandas()
    if list(frame.columns) != SOURCE_COLUMNS:
        raise ValueError("Unexpected decoded source columns")
    for field_name in ("timestamp", "available_at"):
        values = pd.DatetimeIndex(frame[field_name])
        if values.tz is None or values.isna().any() or (len(values) and values.max() >= FENCE):
            raise ValueError("Decoded temporal source fence failed")
    return frame, source.metadata.num_rows


def independent_profile(bars, calendar, prior):
    """No current snapshot, target value, ATR or production feature helper."""
    sid = calendar["session"]
    start, end = stamp(calendar["start"]), stamp(calendar["end"])
    if sid >= "2025-01-01" or end >= FENCE:
        raise ValueError("Reserve is closed")
    if not calendar["is_open"] or end <= start:
        raise ValueError("Open prior calendar interval required")
    grid = independent_grid(calendar)
    contract = None if prior is None else prior.get("contract")
    profile = dict(session=sid, contract=contract, end=end, available_at=end, source_latest=None,
        expected_bars=len(grid), observed_bars=None, outside_bars=None, ignored_pause_bars=None,
        calendar_verified=bool(calendar["verified"]), reason=None, available=False,
        features=dict(zip(FIELDS, [0., None, None])), high_bar_index=None, low_bar_index=None,
        high_tie_bars=None, low_tie_bars=None)

    def missing(reason):
        profile["reason"] = reason
        return profile

    if prior is None:
        return missing("prior_snapshot_missing")
    if prior["session"] != sid or prior["mode"] != "globex_open" or stamp(prior["end"]) != end:
        raise ValueError("Prior snapshot calendar identity mismatch")
    if contract is None:
        return missing("prior_contract_missing")
    if not prior.get("training_valid"):
        return missing("prior_training_invalid")
    if not len(grid):
        return missing("prior_grid_empty")
    if not set(SOURCE_COLUMNS).issubset(bars.columns):
        raise ValueError("Missing source allowlist columns")
    for field_name in ("timestamp", "available_at"):
        if pd.DatetimeIndex(bars[field_name]).tz is None:
            raise ValueError("Aware source times required")
    # Admit temporal/contract metadata before accessing selected OHLC values.
    mask = ((bars["contract"] == contract) & (bars["timestamp"] >= start) &
            (bars["timestamp"] < end) & (bars["available_at"] <= end))
    admitted = bars.loc[mask, SOURCE_COLUMNS]
    active_ns = utc_ns(grid)
    actual_ns = utc_ns(admitted["timestamp"])
    on_grid = np.isin(actual_ns, active_ns)
    pause = np.zeros(len(admitted), dtype=bool)
    segments = sorted(calendar["segments"], key=lambda pair: stamp(pair[0]))
    for (_, left), (right, _) in zip(segments, segments[1:]):
        pause |= ((admitted["timestamp"] >= stamp(left)) & (admitted["timestamp"] < stamp(right))).to_numpy()
    selected = admitted.loc[on_grid].sort_values("timestamp", kind="stable")
    outside = (~on_grid) & (~pause)
    latest = selected["available_at"].max() if len(selected) else None
    profile.update(observed_bars=len(selected), outside_bars=int(outside.sum()),
                   ignored_pause_bars=int(pause.sum()), source_latest=latest)
    if selected["timestamp"].duplicated().any():
        return missing("prior_duplicate_source_bars")
    if outside.any():
        return missing("prior_unexpected_source_bars")
    if len(selected) != len(grid) or not np.array_equal(utc_ns(selected["timestamp"]), active_ns):
        return missing("prior_grid_incomplete")
    if not (selected["available_at"] == selected["timestamp"] + pd.Timedelta(minutes=5)).all():
        return missing("prior_bar_availability_invalid")
    if stamp(selected.iloc[-1]["timestamp"]) != end - pd.Timedelta(minutes=5):
        return missing("prior_end_bar_missing")
    prices = selected.loc[:, ["open", "high", "low", "close"]].to_numpy(dtype=float)
    if not np.isfinite(prices).all() or (prices <= 0).any():
        return missing("prior_prices_invalid")
    opening, high, low, closing = prices.T
    if ((high < opening).any() or (high < closing).any() or (low > opening).any()
            or (low > closing).any() or (high < low).any()):
        return missing("prior_OHLC_incoherent")
    # Exact equality + ascending slots make first ties deterministic.
    highest, lowest = max(high), min(low)
    high_ids, low_ids = np.flatnonzero(high == highest), np.flatnonzero(low == lowest)
    hi, lo = int(high_ids[0]), int(low_ids[0])
    profile.update(available=True, high_bar_index=hi, low_bar_index=lo,
        high_tie_bars=len(high_ids), low_tie_bars=len(low_ids),
        features=dict(zip(FIELDS, [1., (hi + .5) / len(grid), (lo + .5) / len(grid)])))
    return profile


def independent_context(current, calendar_records, profiles):
    """Actual previous calendar interval chosen before profile lookup or quality."""
    cut, sid = stamp(current["cutoff"]), current["session"]
    if sid >= "2025-01-01" or cut >= FENCE:
        raise ValueError("Reserve is closed")
    features = dict(zip(FIELDS, [0., None, None]))
    meta = {PREFIX + key: None for key in ("source_session", "source_contract", "source_end",
        "source_latest", "available_at", "expected_bars", "observed_bars", "outside_bars",
        "ignored_pause_bars", "calendar_verified")}
    meta[PREFIX + "reason"] = "current_calendar_missing"
    current_calendar = next((c for c in calendar_records if c["session"] == sid and c["is_open"]), None)
    if current_calendar is None:
        return features, meta
    start, finish = stamp(current_calendar["start"]), stamp(current_calendar["end"])
    if not start <= cut < finish:
        meta[PREFIX + "reason"] = "publication_outside_open_session"
        return features, meta
    closed = [c for c in calendar_records if c["is_open"] and stamp(c["end"]) <= start]
    if not closed:
        meta[PREFIX + "reason"] = "no_prior_session"
        return features, meta
    prior = max(closed, key=lambda c: stamp(c["end"]))
    end = stamp(prior["end"])
    meta.update({PREFIX + "source_session": prior["session"], PREFIX + "source_end": end,
        PREFIX + "available_at": end, PREFIX + "expected_bars": len(independent_grid(prior)),
        PREFIX + "calendar_verified": bool(prior["verified"])})
    profile = profiles.get(prior["session"])
    if profile is None:
        meta[PREFIX + "reason"] = "prior_profile_missing"
        return features, meta
    if profile["session"] != prior["session"] or stamp(profile["end"]) != end:
        raise ValueError("Prior profile calendar mismatch")
    if stamp(profile["available_at"]) != end:
        raise ValueError("Prior profile availability mismatch")
    if profile.get("source_latest") is not None and stamp(profile["source_latest"]) > end:
        raise ValueError("Future prior source")
    for key in ("contract", "source_latest", "expected_bars", "observed_bars", "outside_bars", "ignored_pause_bars"):
        name = "source_contract" if key == "contract" else key
        meta[PREFIX + name] = profile[key]
    reason = profile["reason"]
    if current.get("contract") is None:
        reason = "current_contract_missing"
    elif profile["contract"] != current["contract"]:
        reason = "prior_contract_mismatch"
    meta[PREFIX + "reason"] = reason
    if reason is None and profile["available"]:
        features = dict(profile["features"])
    return features, meta


def equal_metadata(actual, expected):
    if isinstance(expected, pd.Timestamp):
        assert actual is not None and stamp(actual) == expected
    else:
        assert actual == expected, (actual, expected)


def verify_rows(old, new, bars, records):
    """Injectable full independent source/legacy audit, safe for synthetic tests."""
    assert len(old) == len(new)
    assert len({c["session"] for c in records}) == len(records)
    assert all(c["session"] < "2025-01-01" for c in records)
    assert all(r["session"] < "2025-01-01" for r in old)
    daily = {r["session"]: r for r in old if r["mode"] == "globex_open"}
    assert len(daily) == sum(r["mode"] == "globex_open" for r in old)
    for name in ("timestamp", "available_at"):
        values = pd.DatetimeIndex(bars[name])
        assert values.tz is not None and not values.isna().any()
        assert not len(values) or values.max() < FENCE
    # Group using temporal metadata only. Never add undeclared source fields.
    local = bars["timestamp"].dt.tz_convert("America/New_York").dt.tz_localize(None)
    sessions = (local + pd.Timedelta(hours=6)).dt.strftime("%Y-%m-%d")
    grouped = {sid: frame for sid, frame in bars.loc[:, SOURCE_COLUMNS].groupby(sessions, sort=False)}
    empty = bars.loc[:, SOURCE_COLUMNS].iloc[:0]
    profiles = {c["session"]: independent_profile(grouped.get(c["session"], empty), c, daily.get(c["session"]))
                for c in records if c["is_open"]}
    availability, reasons = {}, {}
    for original, augmented in zip(old, new):
        assert original["session"] == augmented["session"]
        assert set(augmented) == set(original) | {PREFIX + k for k in ("source_session", "source_contract",
            "source_end", "source_latest", "available_at", "expected_bars", "observed_bars",
            "outside_bars", "ignored_pause_bars", "calendar_verified", "reason")}
        for key, value in original.items():
            if key == "features":
                assert set(augmented[key]) == set(value) | set(FIELDS)
                assert all(augmented[key][name] == v for name, v in value.items())
            else:
                assert augmented[key] == value, (original["session"], key, "legacy changed")
        expected, metadata = independent_context(original, records, profiles)
        for key, value in expected.items():
            assert augmented["features"][key] == value, (original["session"], key)
        for key, value in metadata.items():
            equal_metadata(augmented[key], value)
        cut = stamp(original["cutoff"])
        for suffix in ("source_end", "source_latest", "available_at"):
            value = augmented[PREFIX + suffix]
            assert value is None or stamp(value) <= cut
        mode = original["mode"]
        availability[mode] = availability.get(mode, 0) + int(expected[FIELDS[0]] == 1)
        reason = metadata[PREFIX + "reason"]
        if reason is not None:
            by_mode = reasons.setdefault(mode, {})
            by_mode[reason] = by_mode.get(reason, 0) + 1
    return dict(rows_reconstructed=len(new), available_by_mode=availability,
        missing_reasons_by_mode=reasons, source_profiles=len(profiles),
        source_profiles_available=sum(p["available"] for p in profiles.values()),
        profiles_with_high_ties=sum((p["high_tie_bars"] or 0) > 1 for p in profiles.values()),
        profiles_with_low_ties=sum((p["low_tie_bars"] or 0) > 1 for p in profiles.values()),
        legacy_fields_and_order_unchanged=True, actual_prior_calendar_before_quality=True,
        actual_prior_end_no_later_than_current_calendar_start=True, no_older_good_backfill=True,
        full_same_contract_OHLC_grid_independently_checked=True, first_exact_tie_halfbar_phase=True,
        exact_UTC_nanoseconds_without_rounding=True, current_target_values_used_for_new_features=0,
        holdout_price_rows_read=0)


def immutable_result(name, result):
    raw = (json.dumps(result, indent=2, allow_nan=False) + "\n").encode("utf-8")
    path = ROOT / name
    if path.exists():
        assert path.read_bytes() == raw, "Immutable audit output differs"
    else:
        path.write_bytes(raw)


def source_audit(source_freeze):
    """Run only after root authorization and an actual frozen cache build."""
    if not re.fullmatch(r"[0-9a-f]{40}", source_freeze):
        raise ValueError("Explicit full source freeze SHA required")
    fm = read("data/manifests/prior_extrema_clock_features_v52.json")
    assert fm["source_phase_a_freeze"] == source_freeze
    assert fm["new_columns"] == FIELDS and fm["rows"] == 4130
    assert fm["decoded_columns"] == SOURCE_COLUMNS and fm["volume_columns_decoded"] == 0
    for path_key, hash_key in (("input","input_sha256"),("output","output_sha256"),
            ("parent_feature_manifest","parent_manifest_sha256"),("bar_cache","bar_cache_sha256"),
            ("feature_groups","feature_groups_sha256"),("parent_feature_groups","parent_feature_groups_sha256"),
            ("calendar","calendar_sha256"),("protocol","protocol_sha256")):
        assert sha(fm[path_key]) == fm[hash_key], path_key
    for path, expected in fm["code_files_sha256"].items():
        assert sha(path) == expected, path
    parent = read(fm["parent_feature_manifest"])
    assert parent["output_sha256"] == fm["input_sha256"]
    assert parent["bar_cache_sha256"] == fm["bar_cache_sha256"]
    assert fm["source_footer_fences_before_price_decoding"] and fm["own_source_metadata_fences"]
    assert not fm["calendar_certification_changed"] and not fm["receipt_times_certified"]
    assert not fm["final_test_opened"] and not fm["predictive_metrics_calculated"]
    groups = read(fm["feature_groups"])
    parent_groups = read(fm["parent_feature_groups"])
    assert groups == {**parent_groups, "prior_extrema_clock": FIELDS}
    # No production clock helper or builder reconstruction is imported.
    from src.data.cme_calendar import build_calendar, calendar_rows_for_csv
    calendar = build_calendar()
    pd.testing.assert_frame_equal(calendar_rows_for_csv(calendar).reset_index(drop=True),
        pd.read_csv(ROOT / fm["calendar"]).reset_index(drop=True), check_dtype=False)
    bars, source_rows = fenced_source(ROOT / fm["bar_cache"])
    old, new = read(fm["input"]), read(fm["output"])
    assert len(old) == len(new) == 4130
    assert all(sum(r["mode"] == mode for r in new) == 2065 for mode in ("globex_open", "midnight"))
    result = verify_rows(old, new, bars, calendar.to_dict("records"))
    assert result["source_profiles"] == fm["source_profiles"]
    assert result["source_profiles_available"] == fm["source_profiles_available"]
    assert {m:c["available"] for m,c in fm["availability_by_mode"].items()} == result["available_by_mode"]
    assert {m:c["reasons"] for m,c in fm["availability_by_mode"].items()} == result["missing_reasons_by_mode"]
    result.update(source_phase_a_freeze=source_freeze, feature_manifest_sha256=sha("data/manifests/prior_extrema_clock_features_v52.json"),
        feature_input_sha256=sha(fm["output"]), source_bar_cache_sha256=sha(fm["bar_cache"]),
        footer_fence_before_price_decode=True, decoded_columns=SOURCE_COLUMNS, source_rows=source_rows,
        production_clock_helper_calls=0, scores_read=False, forecasts_replayed=0,
        audit_script_sha256=sha("scripts/audit_prior_extrema_clock_v52.py"),
        shared_calendar_disclosure="Frozen product calendar construction shared; slot generation, source quality, extrema ties, selection and metadata reconstructed independently.")
    immutable_result("results/PRIOR_EXTREMA_CLOCK_V52_FEATURE_VERIFICATION.json", result)
    return result


def independent_mask(row, kind):
    features = dict(row["features"])
    if kind == "baseline":
        features = {k:v for k,v in features.items() if k not in FIELDS}
    elif kind == "blank":
        features.update({key:None for key in FIELDS})
    elif kind == "quality":
        for key in FIELDS[1:]:
            if features.get(key) is not None:
                features[key] = 0.
    elif kind != "values":
        raise ValueError("Unknown matched context")
    return {**row, "features":features}


def manual_matrix(rows, columns):
    raw = np.asarray([[r["features"].get(c) for c in columns] for r in rows], dtype=float)
    median = np.array([np.median(v[np.isfinite(v)]) if np.isfinite(v).any() else 0. for v in raw.T])
    missing = ~np.isfinite(raw)
    return median, np.column_stack([np.where(missing, median, raw), missing.astype(float)])


def manual_query(row, columns, median):
    raw = np.asarray([row["features"].get(c) for c in columns], dtype=float)
    missing = ~np.isfinite(raw)
    return np.r_[np.where(missing, median, raw), missing.astype(float)][None,:]


def manual_targets(rows):
    return np.asarray([[(r["hod"]-r["observed"][0])/r["atr"],
                        (r["observed"][1]-r["lod"])/r["atr"]] for r in rows])


def independent_leaf_weights(leaves, query):
    total = np.zeros(len(leaves))
    for tree in range(leaves.shape[1]):
        chosen = np.flatnonzero(leaves[:,tree] == query[tree])
        assert len(chosen)
        total[chosen] += 1/len(chosen)/leaves.shape[1]
    return total / total.sum()


def baseline_row(row):
    """Remove only explicitly new provenance and method identity, then compare ALL remaining fields."""
    skip = {"feature_set", "model_family", "feature_groups", "prior_extrema_clock_mode",
            "prior_extrema_clock_tick_times_certified", "prior_extrema_clock_receipts_certified"}
    return {k:v for k,v in row.items() if k not in skip and not k.startswith(PREFIX)}


def replay_audit():
    """Explicitly authorized post-score replay; never runs from source-only mode."""
    from scripts.audit_kernel_mixture_v41 import manual_bandwidth, manual_candidates, manual_scores
    from src.models.smooth_rectangle_v12 import SmoothRectangle
    from experiments.run_extensions_v7 import publication_query
    cfg = read("configs/midnight_prior_extrema_clock_v52.json")
    run = read(f"results/{EXP}.json")
    assert cfg == run["config"]
    source = read("results/PRIOR_EXTREMA_CLOCK_V52_FEATURE_VERIFICATION.json")
    assert source["rows_reconstructed"] == 4130 and not source["scores_read"]
    assert sha(cfg["feature_input"]) == cfg["prior_extrema_clock_feature_sha256"] == source["feature_input_sha256"]
    assert sha(cfg["feature_manifest"]) == cfg["prior_extrema_clock_manifest_sha256"] == source["feature_manifest_sha256"]
    assert sha("src/models/prior_extrema_clock_v52.py") == cfg["prior_extrema_clock_model_sha256"]
    rows = [r for r in read(cfg["feature_input"]) if r["mode"] == "midnight"]
    for row in rows:
        assert row["session"] < "2025-01-01"
        for key in ("cutoff", "end", "feature_source_latest"):
            if row.get(key) is not None:
                row[key] = stamp(row[key])
    groups = read(cfg["feature_groups_file"])
    columns = [c for group in cfg["feature_sets"]["clock_context"] for c in groups[group]]
    outputs = {kind:{wm:read(f"data/processed/{EXP}_midnight_clock_{kind}__clock_context_{wm}_journal.json")
        for wm in ("W1","W2")} for kind in ("baseline","blank","quality","values")}
    baseline_count = 0
    for wm in ("W1","W2"):
        reference = read(f"data/processed/EXP-20261125-022_midnight_smooth_scott__deviations_{wm}_journal.json")
        assert len(reference) == len(outputs["baseline"][wm]) == 1551
        for actual, expected in zip(outputs["baseline"][wm], reference):
            assert baseline_row(actual) == baseline_row(expected), (wm, actual["session"], "022 baseline row changed")
            baseline_count += 1
    count, ready_queries, max_mass_error, max_weight_error, monthly_checks = 0, 0, 0., 0., 0
    for kind in ("blank","quality","values"):
        model = SmoothRectangle(columns, "scott")
        stored = {wm:{r["session"]:r for r in outputs[kind][wm]} for wm in ("W1","W2")}
        support = None
        fit_key = None
        for i, current in enumerate(rows):
            if not cfg["evaluation_start"] <= current["session"] <= cfg["evaluation_end"]:
                continue
            history = [r for r in rows[:i] if r["training_valid"] and r["end"] <= current["cutoff"]][-504:]
            if not current["valid"] or len(history) < 60:
                continue
            query = publication_query(current)
            masked = independent_mask(query, kind)
            fit_history = [independent_mask(r, kind) for r in history]
            quality = independent_mask(query, "quality")
            assert [query["features"].get(k) is None for k in FIELDS] == [quality["features"].get(k) is None for k in FIELDS]
            for wm in ("W1","W2"):
                prediction = model.forecast(fit_history, masked, wm)
                observed = stored[wm][current["session"]]
                for field in ("hod_zone","lod_zone","width_cap","state_probabilities","predictive_rectangle_mass"):
                    assert np.array_equal(prediction[field], observed[field]), (kind,wm,current["session"],field)
                # Independent vectors, imputation, target pairs and leaf weights;
                # fitted tree objects themselves are deliberately shared.
                if model.meta["model_fit_cutoff"] is not None:
                    if fit_key != model.meta["model_fit_cutoff"]:
                        support = fit_history
                        fit_key = model.meta["model_fit_cutoff"]
                        median, matrix = manual_matrix(support, columns)
                        assert np.array_equal(median, model.model.median)
                        assert np.array_equal(matrix, model.model.x)
                        assert np.array_equal(manual_targets(support), model.y)
                        assert np.array_equal(model.model.forest.apply(matrix), model.model.leaves)
                        monthly_checks += 1
                    median, matrix = manual_matrix(support, columns)
                    leaves = model.model.forest.apply(matrix)
                    q = manual_query(masked, columns, median)
                    weights = independent_leaf_weights(leaves, model.model.forest.apply(q)[0])
                else:
                    median, matrix = manual_matrix(fit_history, columns)
                    q = manual_query(masked, columns, median)[0]
                    spread = np.maximum(np.quantile(matrix,.75,axis=0)-np.quantile(matrix,.25,axis=0),1e-6)
                    spread[len(columns):] = 1.
                    ids = np.argsort(np.sum(((matrix-q)/spread)**2,axis=1),kind="stable")[:max(60,int(math.ceil(len(history)/4)))]
                    assert np.array_equal(model.y, manual_targets([fit_history[j] for j in ids]))
                    weights = np.full(len(ids),1/len(ids))
                weight_error = float(np.max(np.abs(weights-model.w)))
                max_weight_error = max(max_weight_error,weight_error)
                assert weight_error < 1e-14
                bands = manual_bandwidth(model.y,model.w,current["atr"])
                assert np.allclose(bands, observed["kernel_bandwidth_atr"],rtol=0,atol=1e-12)
                assert abs(1/np.sum(model.w**2)-observed["effective_support"]) < 1e-10
                high, low = manual_candidates(model.y,model.w,masked,wm)
                scores = manual_scores(model.y,model.w,bands,masked,wm,high,low)
                hi, lo = np.unravel_index(np.argmax(scores),scores.shape)
                assert observed["hod_zone"][0] == float(high[hi]) and observed["lod_zone"][1] == float(low[lo])
                error = abs(float(scores[hi,lo])-observed["predictive_rectangle_mass"])
                max_mass_error = max(max_mass_error,error)
                assert error < 1e-12
                assert observed["prior_extrema_clock_mode"] == kind
                count += 1
            ready_queries += 1
        print("clock replay",kind,count,flush=True)
    assert count == 9270 and ready_queries == 4635 and baseline_count == 3102
    result = dict(experiment_id=EXP,matched_outputs_recomputed=count,ready_model_queries=ready_queries,
        baseline022_exact_all_rows=baseline_count,monthly_matrix_checks=monthly_checks,
        max_rectangle_mass_error=max_mass_error,max_leaf_weight_error=max_weight_error,
        independent_mask_vectors_targets_weights_bandwidth_grid_CDF=True,
        holdout_price_rows_read=0,feature_verification_sha256=sha("results/PRIOR_EXTREMA_CLOCK_V52_FEATURE_VERIFICATION.json"),
        disclosure="Forest fitting/core Scott replay shared; masking, vector imputation, support targets, leaf weight arithmetic, bandwidth, candidates and CDF scores independently reconstructed.")
    immutable_result(f"results/{EXP}_CLOCK_VERIFICATION.json",result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=("source","replay"), required=True)
    parser.add_argument("--source-freeze", required=True)
    args = parser.parse_args()
    if args.mode == "source":
        result = source_audit(args.source_freeze)
    else:
        verification = read("results/PRIOR_EXTREMA_CLOCK_V52_FEATURE_VERIFICATION.json")
        assert verification["source_phase_a_freeze"] == args.source_freeze
        from threadpoolctl import threadpool_limits
        with threadpool_limits(limits=1):
            result = replay_audit()
    print(json.dumps(result,indent=2))


if __name__ == "__main__":
    main()

