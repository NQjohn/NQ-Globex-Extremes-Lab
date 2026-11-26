"""Independent all-pairs closed-CLOSE DD/DU audit and matched Scott replay.

No real source I/O occurs at import. Source-only execution requires a frozen
build and explicit root authorization. No production excursion helper is called.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import math
from numbers import Real
from pathlib import Path
import re
import sys
import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
ROOT = Path(__file__).resolve().parents[1]
EXP = "EXP-20261126-060"
FIELDS = ["close_drawdown_available","close_drawdown_atr","close_drawup_atr"]
SOURCE_COLUMNS = ["timestamp","available_at","contract","close"]
PREFIX = "close_drawdown_"
FENCE = pd.Timestamp("2025-01-01T00:00Z")
PROVENANCE = {PREFIX+k for k in ("source_latest","available_at","contract","bar_count",
    "grid_start","grid_end","grid_complete","reason")}


def read(name):
    return json.loads((ROOT/name).read_text(encoding="utf-8"))


def sha(name):
    with (ROOT/name).open("rb") as stream:
        return hashlib.file_digest(stream,"sha256").hexdigest()


def aware(value):
    value = pd.Timestamp(value)
    if pd.isna(value) or value.tzinfo is None:
        raise ValueError("Complete aware timestamp required")
    return value


def utc_ns(values):
    values = pd.DatetimeIndex(values)
    if values.tz is None or values.isna().any():
        raise ValueError("Complete aware source timestamps required")
    return values.tz_convert("UTC").as_unit("ns").asi8


def fenced_source(path,factory=pq.ParquetFile):
    source = factory(path)
    schema = source.schema_arrow
    if not set(SOURCE_COLUMNS).issubset(schema.names):
        raise ValueError("Four declared source columns required")
    for name in ("timestamp","available_at"):
        field = schema.field(name)
        if not pa.types.is_timestamp(field.type) or field.type.tz is None:
            raise ValueError("Aware timestamp footer required")
        index = schema.names.index(name)
        for group in range(source.num_row_groups):
            stats = source.metadata.row_group(group).column(index).statistics
            if stats is None or not stats.has_min_max or stats.null_count != 0:
                raise ValueError("Complete non-null footer extrema required")
            minimum,maximum = aware(stats.min),aware(stats.max)
            if maximum >= FENCE or minimum >= FENCE or minimum > maximum:
                raise ValueError("Reserve blocked before CLOSE decoding")
    bars = source.read(columns=SOURCE_COLUMNS).to_pandas()
    if list(bars.columns) != SOURCE_COLUMNS:
        raise ValueError("Unexpected source columns decoded")
    for name in ("timestamp","available_at"):
        values = pd.DatetimeIndex(bars[name])
        if values.tz is None or values.isna().any() or (len(values) and values.max() >= FENCE):
            raise ValueError("Decoded source temporal fence failed")
    return bars,source.metadata.num_rows


def quadratic_excursions(closes,atr):
    """All i<=j pairs, no production running-peak/trough calculation."""
    values = np.asarray(closes,dtype=float)
    if values.ndim != 1 or not len(values) or not np.isfinite(values).all() or (values <= 0).any():
        raise ValueError("Finite positive ordered closes required")
    differences = values[:,None]-values[None,:]
    ordered = differences[np.triu_indices(len(values))]
    # i=j contributes exact zero, including for flat paths.
    raw_down = max(0.,float(np.max(ordered)))
    raw_up = max(0.,float(np.max(-ordered)))
    with np.errstate(over="ignore",invalid="ignore",divide="ignore"):
        down,up = float(np.divide(raw_down,atr)),float(np.divide(raw_up,atr))
    if not np.isfinite([down,up]).all() or min(down,up) < 0:
        raise ValueError("Nonfinite normalized excursion")
    assert max(raw_down,raw_up) == float(np.max(values)-np.min(values))
    return down,up


def independent_context(bars,row):
    cut = aware(row["cutoff"])
    if row["session"] >= "2025-01-01" or cut >= FENCE:
        raise ValueError("Reserve is closed")
    features = dict(zip(FIELDS,[0.,None,None]))
    meta = dict(close_drawdown_source_latest=None,close_drawdown_available_at=None,
        close_drawdown_contract=None,close_drawdown_bar_count=None,
        close_drawdown_grid_start=None,close_drawdown_grid_end=None,
        close_drawdown_grid_complete=False,close_drawdown_reason="not_midnight")
    if row["mode"] == "globex_open":
        return features,meta
    if row["mode"] != "midnight":
        raise ValueError("Original mode required")
    local = cut.tz_convert("America/New_York")
    if local.time().isoformat() != "00:00:00" or str(local.date()) != row["session"]:
        raise ValueError("Midnight NY identity mismatch")
    start = cut-pd.Timedelta(hours=6)
    if start.tz_convert("America/New_York").time().isoformat() != "18:00:00":
        raise ValueError("Full six-hour prefix required")
    contract = row.get("contract")
    meta.update(close_drawdown_contract=contract,close_drawdown_grid_start=start,
                close_drawdown_grid_end=cut-pd.Timedelta(minutes=5))
    if contract is None:
        meta["close_drawdown_reason"] = "current_contract_missing"
        return features,meta
    atr = row.get("atr")
    if isinstance(atr,(bool,np.bool_)) or not isinstance(atr,Real) or not math.isfinite(atr) or atr <= 0:
        meta["close_drawdown_reason"] = "invalid_original_ATR"
        return features,meta
    if not set(SOURCE_COLUMNS).issubset(bars.columns):
        raise ValueError("Four declared source columns required")
    for name in ("timestamp","available_at"):
        if pd.DatetimeIndex(bars[name]).tz is None:
            raise ValueError("Aware source metadata required")
    admitted = ((bars["contract"] == contract) & (bars["timestamp"] >= start)
                & (bars["timestamp"] < cut) & (bars["available_at"] <= cut))
    selected = bars.loc[admitted,SOURCE_COLUMNS].sort_values("timestamp",kind="stable")
    meta["close_drawdown_bar_count"] = len(selected)
    meta["close_drawdown_source_latest"] = selected["available_at"].max() if len(selected) else None
    if selected["timestamp"].duplicated().any():
        meta["close_drawdown_reason"] = "duplicate_source_bars"
        return features,meta
    grid = pd.date_range(start,cut,freq="5min",inclusive="left")
    assert len(grid) == 72
    if len(selected) != 72 or not np.array_equal(utc_ns(selected["timestamp"]),utc_ns(grid)):
        meta["close_drawdown_reason"] = "incomplete_or_non_grid_prefix"
        return features,meta
    if not (selected["available_at"] == selected["timestamp"]+pd.Timedelta(minutes=5)).all():
        meta["close_drawdown_reason"] = "availability_not_barend"
        return features,meta
    meta.update(close_drawdown_grid_complete=True,close_drawdown_available_at=cut)
    # Only now inspect numeric CLOSE. No session-open price is prepended.
    values = selected["close"].to_numpy(dtype=float)
    if not np.isfinite(values).all() or (values <= 0).any():
        meta["close_drawdown_reason"] = "invalid_close_prices"
        return features,meta
    try:
        down,up = quadratic_excursions(values,atr)
    except ValueError:
        meta["close_drawdown_reason"] = "nonfinite_normalized_excursion"
        return features,meta
    assert meta["close_drawdown_source_latest"] == cut
    features.update(zip(FIELDS,[1.,down,up]))
    meta["close_drawdown_reason"] = None
    return features,meta


def verify_rows(old,new,bars):
    assert len(old) == len(new)
    for name in ("timestamp","available_at"):
        values = pd.DatetimeIndex(bars[name])
        assert values.tz is not None and not values.isna().any()
        assert not len(values) or values.max() < FENCE
    local = bars["timestamp"].dt.tz_convert("America/New_York").dt.tz_localize(None)
    sessions = (local+pd.Timedelta(hours=6)).dt.strftime("%Y-%m-%d")
    groups = {sid:d for sid,d in bars.loc[:,SOURCE_COLUMNS].groupby(sessions,sort=False)}
    empty = bars.loc[:,SOURCE_COLUMNS].iloc[:0]
    counts,zeros = {},0
    for original,actual in zip(old,new):
        assert original["session"] == actual["session"] < "2025-01-01"
        assert set(actual) == set(original) | PROVENANCE
        for key,value in original.items():
            if key == "features":
                assert set(actual[key]) == set(value) | set(FIELDS)
                assert all(actual[key][k] == v for k,v in value.items())
            else:
                assert actual[key] == value,(original["session"],key,"legacy changed")
        expected,metadata = independent_context(groups.get(original["session"],empty),original)
        assert {k:actual["features"][k] for k in FIELDS} == expected
        for key,value in metadata.items():
            if isinstance(value,pd.Timestamp):
                assert actual[key] is not None and aware(actual[key]) == value,(original["session"],key)
            else:
                assert actual[key] == value,(original["session"],key)
        cut = aware(original["cutoff"])
        for suffix in ("source_latest","available_at","grid_start","grid_end"):
            value = actual[PREFIX+suffix]
            assert value is None or aware(value) <= cut
        if original.get("feature_source_latest") is not None:
            assert aware(original["feature_source_latest"]) <= cut
        mode = original["mode"]
        c = counts.setdefault(mode,dict(rows=0,available=0,missing=0,reasons={}))
        c["rows"] += 1
        c["available"] += int(expected[FIELDS[0]] == 1.)
        c["missing"] += int(expected[FIELDS[0]] == 0.)
        reason = metadata[PREFIX+"reason"]
        if reason is not None:
            c["reasons"][reason] = c["reasons"].get(reason,0)+1
        zeros += int(expected[FIELDS[0]] == 1. and expected[FIELDS[1]] == expected[FIELDS[2]] == 0.)
    return dict(rows_reconstructed=len(new),counts_by_mode=counts,flat_zero_zero_contexts=zeros,
        ordered_close_pairs_checked=sum(c["available"] for c in counts.values())*2628,
        all_legacy_fields_features_order_unchanged=True,no_production_excursion_helper_calls=True,
        independent_quadratic_all_ordered_close_pairs=True,first_close_18_05_not_session_open=True,
        exact72_closed_bars_before_cutoff=True,source_filter_before_close_inspection=True,
        no_current_truth_valid_or_training_gate=True,original_closed_ATR_not_recomputed=True,
        full_missing_prefix_not_backfilled=True,holdout_price_rows_read=0)


def immutable_result(path,result):
    raw = (json.dumps(result,indent=2,allow_nan=False)+"\n").encode("utf-8")
    target = ROOT/path
    if target.exists():
        assert target.read_bytes() == raw,"Immutable audit result differs"
    else:
        target.write_bytes(raw)


def source_audit(source_freeze):
    if not re.fullmatch(r"[0-9a-f]{40}",source_freeze):
        raise ValueError("Explicit full source freeze SHA required")
    fm_path = "data/manifests/close_drawdown_features_v53.json"
    fm = read(fm_path)
    assert fm["source_phase_a_freeze"] == source_freeze
    assert fm["new_columns"] == FIELDS and fm["rows"] == 4130
    assert fm["decoded_columns"] == SOURCE_COLUMNS and fm["high_low_open_volume_columns_decoded"] == 0
    assert fm["target_fields_used"] == 0 and not fm["current_target_quality_used_as_context_gate"]
    assert not fm["ATR_recomputed"] and not fm["cross_roll_return_calculated"]
    assert fm["source_footer_fences_before_close_decoding"] and fm["own_source_metadata_fences"]
    assert fm["holdout_price_rows_read"] == 0 and not fm["final_test_opened"]
    assert not fm["predictive_metrics_calculated"] and not fm["historical_receipts_certified"]
    assert not fm["calendar_policy_changed"] and fm["legacy_rows_and_values_preserved"]
    for key,hash_key in (("input","input_sha256"),("output","output_sha256"),
            ("parent_feature_manifest","parent_manifest_sha256"),("parent_feature_groups","parent_feature_groups_sha256"),
            ("feature_groups","feature_groups_sha256"),("bar_cache","bar_cache_sha256"),
            ("protocol","protocol_sha256")):
        assert sha(fm[key]) == fm[hash_key],key
    for path,expected in fm["code_files_sha256"].items():
        assert sha(path) == expected,path
    parent = read(fm["parent_feature_manifest"])
    assert parent["output_sha256"] == fm["input_sha256"] and parent["bar_cache_sha256"] == fm["bar_cache_sha256"]
    assert read(fm["feature_groups"]) == {**read(fm["parent_feature_groups"]),"close_drawdown":FIELDS}
    bars,source_rows = fenced_source(ROOT/fm["bar_cache"])
    old,new = read(fm["input"]),read(fm["output"])
    assert len(old) == len(new) == 4130
    assert all(sum(r["mode"] == mode for r in new) == 2065 for mode in ("globex_open","midnight"))
    result = verify_rows(old,new,bars)
    assert result["counts_by_mode"] == fm["counts_by_mode"]
    assert result["counts_by_mode"]["globex_open"]["available"] == 0
    result.update(source_phase_a_freeze=source_freeze,feature_input_sha256=sha(fm["output"]),
        feature_manifest_sha256=sha(fm_path),source_bar_cache_sha256=sha(fm["bar_cache"]),
        source_rows=source_rows,decoded_columns=SOURCE_COLUMNS,footer_fence_before_close_decode=True,
        scores_read=False,forecasts_replayed=0,audit_script_sha256=sha("scripts/audit_close_drawdown_v53.py"),
        limitations=["Quadratic audit compares all pairs of completed five-minute closes, not intrabar moves or execution drawdown.",
                    "Original closed ATR proxy, contract/calendar/source and nominal receipt limitations remain."])
    immutable_result("results/CLOSE_DRAWDOWN_V53_FEATURE_VERIFICATION.json",result)
    return result


def verify_feature_lineage(manifest,fm):
    assert str(manifest["feature_input"]).replace("\\","/") == str(fm["output"]).replace("\\","/")
    assert manifest["feature_input_sha256"] == fm["output_sha256"] and manifest["holdout_price_rows_read"] == 0
    source_audit(fm["source_phase_a_freeze"])
    rows = [r for r in read(fm["output"]) if r["mode"] == "midnight" and "2019-01-01" <= r["session"] <= "2024-12-31"]
    assert len(rows) == len({r["session"] for r in rows}) == 1551
    return fm,rows


def independent_mask(row,kind):
    f = dict(row["features"])
    if kind == "baseline":
        f = {k:v for k,v in f.items() if k not in FIELDS}
    elif kind == "blank":
        f.update({k:None for k in FIELDS})
    elif kind == "quality":
        for key in FIELDS[1:]:
            if f.get(key) is not None:
                f[key] = 0.
    elif kind != "values":
        raise ValueError("Unknown matched close excursion control")
    return {**row,"features":f}


def baseline_row(row):
    return {k:v for k,v in row.items() if k not in ("feature_set","model_family","feature_groups")
            and not k.startswith("close_drawdown_")}


def replay_audit():
    from scripts.audit_kernel_mixture_v41 import manual_bandwidth,manual_candidates,manual_scores
    from scripts.audit_prior_extrema_clock_v52 import manual_matrix,manual_query,manual_targets,independent_leaf_weights
    from src.models.smooth_rectangle_v12 import SmoothRectangle
    from experiments.run_extensions_v7 import publication_query
    cfg = read("configs/midnight_close_drawdown_v53.json")
    run = read(f"results/{EXP}.json")
    assert cfg == run["config"] and cfg["implementation_only"] is False
    proof = read("results/CLOSE_DRAWDOWN_V53_FEATURE_VERIFICATION.json")
    assert proof["rows_reconstructed"] == 4130 and not proof["scores_read"]
    assert sha(cfg["feature_input"]) == cfg["close_drawdown_feature_sha256"] == proof["feature_input_sha256"]
    assert sha(cfg["feature_manifest"]) == cfg["close_drawdown_manifest_sha256"] == proof["feature_manifest_sha256"]
    assert sha("src/models/close_drawdown_v53.py") == cfg["close_drawdown_model_sha256"]
    data = [r for r in read(cfg["feature_input"]) if r["mode"] == "midnight"]
    for row in data:
        assert row["session"] < "2025-01-01"
        for key in ("cutoff","end","feature_source_latest"):
            if row.get(key) is not None:
                row[key] = aware(row[key])
    groups = read(cfg["feature_groups_file"])
    columns = [c for group in cfg["feature_sets"]["close_drawdown_context"] for c in groups[group]]
    outputs = {kind:{wm:read(f"data/processed/{EXP}_midnight_close_drawdown_{kind}__close_drawdown_context_{wm}_journal.json")
        for wm in ("W1","W2")} for kind in ("baseline","blank","quality","values")}
    baseline_count = 0
    for wm in ("W1","W2"):
        reference = read(f"data/processed/EXP-20261125-022_midnight_smooth_scott__deviations_{wm}_journal.json")
        assert len(reference) == len(outputs["baseline"][wm]) == 1551
        for actual,expected in zip(outputs["baseline"][wm],reference):
            assert baseline_row(actual) == baseline_row(expected),(wm,actual["session"],"022 baseline changed")
            baseline_count += 1
    count = ready_queries = monthly_checks = 0
    max_mass_error = max_weight_error = 0.
    for kind in ("blank","quality","values"):
        model = SmoothRectangle(columns,"scott")
        stored = {wm:{r["session"]:r for r in outputs[kind][wm]} for wm in ("W1","W2")}
        support = None
        fit_key = None
        for i,current in enumerate(data):
            if not cfg["evaluation_start"] <= current["session"] <= cfg["evaluation_end"]:
                continue
            history = [r for r in data[:i] if r["training_valid"] and r["end"] <= current["cutoff"]][-504:]
            if not current["valid"] or len(history) < 60:
                continue
            query = publication_query(current)
            masked = independent_mask(query,kind)
            fit_history = [independent_mask(r,kind) for r in history]
            quality = independent_mask(query,"quality")
            assert [query["features"].get(k) is None for k in FIELDS] == [quality["features"].get(k) is None for k in FIELDS]
            for wm in ("W1","W2"):
                prediction = model.forecast(fit_history,masked,wm)
                observed = stored[wm][current["session"]]
                for field in ("hod_zone","lod_zone","width_cap","state_probabilities","predictive_rectangle_mass"):
                    assert np.array_equal(prediction[field],observed[field]),(kind,wm,current["session"],field)
                if model.meta["model_fit_cutoff"] is not None:
                    if fit_key != model.meta["model_fit_cutoff"]:
                        support,fit_key = fit_history,model.meta["model_fit_cutoff"]
                        median,matrix = manual_matrix(support,columns)
                        assert np.array_equal(median,model.model.median) and np.array_equal(matrix,model.model.x)
                        assert np.array_equal(manual_targets(support),model.y)
                        assert np.array_equal(model.model.forest.apply(matrix),model.model.leaves)
                        monthly_checks += 1
                    median,matrix = manual_matrix(support,columns)
                    weights = independent_leaf_weights(model.model.forest.apply(matrix),
                        model.model.forest.apply(manual_query(masked,columns,median))[0])
                else:
                    median,matrix = manual_matrix(fit_history,columns)
                    q = manual_query(masked,columns,median)[0]
                    spread = np.maximum(np.quantile(matrix,.75,axis=0)-np.quantile(matrix,.25,axis=0),1e-6)
                    spread[len(columns):] = 1.
                    ids = np.argsort(np.sum(((matrix-q)/spread)**2,axis=1),kind="stable")[:max(60,int(math.ceil(len(history)/4)))]
                    assert np.array_equal(model.y,manual_targets([fit_history[j] for j in ids]))
                    weights = np.full(len(ids),1/len(ids))
                error = float(np.max(np.abs(weights-model.w)))
                max_weight_error = max(max_weight_error,error)
                assert error < 1e-14
                states = (model.y[:,0]>1e-9).astype(int)+2*(model.y[:,1]>1e-9).astype(int)
                assert np.allclose(np.bincount(states,weights=model.w,minlength=4),observed["state_probabilities"],rtol=0,atol=1e-14)
                bandwidth = manual_bandwidth(model.y,model.w,current["atr"])
                assert np.allclose(bandwidth,observed["kernel_bandwidth_atr"],rtol=0,atol=1e-12)
                assert abs(1/np.sum(model.w**2)-observed["effective_support"]) < 1e-10
                high,low = manual_candidates(model.y,model.w,masked,wm)
                scores = manual_scores(model.y,model.w,bandwidth,masked,wm,high,low)
                hi,lo = np.unravel_index(np.argmax(scores),scores.shape)
                assert observed["hod_zone"][0] == float(high[hi]) and observed["lod_zone"][1] == float(low[lo])
                error = abs(float(scores[hi,lo])-observed["predictive_rectangle_mass"])
                max_mass_error = max(max_mass_error,error)
                assert error < 1e-12 and observed["close_drawdown_mode"] == kind
                count += 1
            ready_queries += 1
        print("close excursion replay",kind,count,flush=True)
    assert count == 9270 and ready_queries == 4635 and baseline_count == 3102
    result = dict(experiment_id=EXP,matched_outputs_recomputed=count,ready_model_queries=ready_queries,
        baseline022_exact_all_rows=baseline_count,monthly_matrix_checks=monthly_checks,
        max_rectangle_mass_error=max_mass_error,max_leaf_weight_error=max_weight_error,
        holdout_price_rows_read=0,feature_verification_sha256=sha("results/CLOSE_DRAWDOWN_V53_FEATURE_VERIFICATION.json"),
        disclosure="Forest fitting/core Scott replay shared; masks, imputation, support labels, leaf weights, bandwidth, candidate grid and CDF arithmetic independently reconstructed.")
    immutable_result(f"results/{EXP}_CLOSE_DRAWDOWN_VERIFICATION.json",result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode",choices=("source","replay"),required=True)
    parser.add_argument("--source-freeze",required=True)
    args = parser.parse_args()
    if args.mode == "source":
        result = source_audit(args.source_freeze)
    else:
        assert read("results/CLOSE_DRAWDOWN_V53_FEATURE_VERIFICATION.json")["source_phase_a_freeze"] == args.source_freeze
        from threadpoolctl import threadpool_limits
        with threadpool_limits(limits=1):
            result = replay_audit()
    print(json.dumps(result,indent=2))


if __name__ == "__main__":
    main()

