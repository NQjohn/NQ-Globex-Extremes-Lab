"""Matched CPI Scott/CDF replay; source-only mode delegates independent lineage QA."""
from __future__ import annotations
import argparse
import hashlib
import json
import math
from pathlib import Path
import sys
import numpy as np
import pandas as pd

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
ROOT = Path(__file__).resolve().parents[1]
EXP = "EXP-20261126-058"
FIELDS = ["cpi_available","cpi_initial_release_age_days","cpi_headline_yoy_pct"]


def read(path):
    return json.loads((ROOT/path).read_text(encoding="utf-8"))


def sha(path):
    with (ROOT/path).open("rb") as stream:
        return hashlib.file_digest(stream,"sha256").hexdigest()


def immutable_result(name,result):
    raw = (json.dumps(result,indent=2,allow_nan=False)+"\n").encode("utf-8")
    path = ROOT/name
    if path.exists():
        assert path.read_bytes() == raw,"Immutable audit result differs"
    else:
        path.write_bytes(raw)



def source_audit(source_freeze):
    from scripts.audit_cpi_feature_lineage_v51 import source_audit as verify
    return verify(source_freeze=source_freeze)


def independent_mask(row,kind):
    features = dict(row["features"])
    if kind == "baseline":
        features = {k:v for k,v in features.items() if k not in FIELDS}
    elif kind == "blank":
        features.update({k:None for k in FIELDS})
    elif kind == "quality":
        for key in FIELDS[1:]:
            if features.get(key) is not None:
                features[key] = 0.
    elif kind != "values":
        raise ValueError("Unknown matched CPI control")
    return {**row,"features":features}


def baseline_row(row):
    skip = {"feature_set","model_family","feature_groups"}
    return {k:v for k,v in row.items() if k not in skip and not k.startswith("cpi_")}


def replay_audit():
    from scripts.audit_kernel_mixture_v41 import manual_bandwidth,manual_candidates,manual_scores
    from scripts.audit_prior_extrema_clock_v52 import manual_matrix,manual_query,manual_targets,independent_leaf_weights
    from src.models.smooth_rectangle_v12 import SmoothRectangle
    from experiments.run_extensions_v7 import publication_query
    run = read(f"results/{EXP}.json")
    cfg = read("configs/midnight_cpi_context_v51_frozen.json")
    assert cfg == run["config"] and cfg["implementation_only"] is False and cfg["global_source_audit_passed"] is True
    proof = read("results/CPI_CONTEXT_V51_FEATURE_VERIFICATION.json")
    assert proof["rows_reconstructed"] == 2065 and not proof["scores_read"]
    assert sha("scripts/audit_cpi_feature_lineage_v51.py") == proof["audit_script_sha256"]
    assert sha(cfg["feature_input"]) == cfg["cpi_feature_sha256"] == proof["feature_input_sha256"]
    assert sha(cfg["feature_manifest"]) == cfg["cpi_manifest_sha256"] == proof["feature_manifest_sha256"]
    assert sha("src/models/cpi_context_v51.py") == cfg["cpi_model_sha256"]
    assert sha(cfg["global_verification"]) == cfg["cpi_global_verification_sha256"]
    assert sha(cfg["feature_preflight"]) == cfg["cpi_feature_preflight_sha256"]
    assert sha(cfg["source_implementation_config"]) == cfg["source_implementation_config_sha256"]
    rows = read(cfg["feature_input"])
    assert len(rows) == 2065 and all(r["mode"] == "midnight" and r["session"] < "2025-01-01" for r in rows)
    for row in rows:
        for key in ("cutoff","end","feature_source_latest"):
            if row.get(key) is not None:
                row[key] = pd.Timestamp(row[key])
    groups = read(cfg["feature_groups_file"])
    columns = [c for group in cfg["feature_sets"]["cpi_context"] for c in groups[group]]
    outputs = {kind:{wm:read(f"data/processed/{EXP}_midnight_cpi_{kind}__cpi_context_{wm}_journal.json")
        for wm in ("W1","W2")} for kind in ("baseline","blank","quality","values")}
    baseline_count = 0
    for wm in ("W1","W2"):
        reference = read(f"data/processed/EXP-20261125-022_midnight_smooth_scott__deviations_{wm}_journal.json")
        assert len(reference) == len(outputs["baseline"][wm]) == 1551
        for actual,expected in zip(outputs["baseline"][wm],reference):
            assert baseline_row(actual) == baseline_row(expected),(wm,actual["session"],"022 baseline mismatch")
            baseline_count += 1
    count = ready_queries = monthly_checks = 0
    max_mass_error = max_weight_error = 0.
    for kind in ("blank","quality","values"):
        model = SmoothRectangle(columns,"scott")
        stored = {wm:{r["session"]:r for r in outputs[kind][wm]} for wm in ("W1","W2")}
        support = None
        fit_key = None
        for i,current in enumerate(rows):
            if not cfg["evaluation_start"] <= current["session"] <= cfg["evaluation_end"]:
                continue
            history = [r for r in rows[:i] if r["training_valid"] and r["end"] <= current["cutoff"]][-504:]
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
                weight_error = float(np.max(np.abs(weights-model.w)))
                max_weight_error = max(max_weight_error,weight_error)
                assert weight_error < 1e-14
                states = (model.y[:,0] > 1e-9).astype(int)+2*(model.y[:,1] > 1e-9).astype(int)
                probabilities = np.bincount(states,weights=model.w,minlength=4)
                assert np.allclose(probabilities,observed["state_probabilities"],rtol=0,atol=1e-14)
                bands = manual_bandwidth(model.y,model.w,current["atr"])
                assert np.allclose(bands,observed["kernel_bandwidth_atr"],rtol=0,atol=1e-12)
                assert abs(1/np.sum(model.w**2)-observed["effective_support"]) < 1e-10
                high,low = manual_candidates(model.y,model.w,masked,wm)
                scores = manual_scores(model.y,model.w,bands,masked,wm,high,low)
                hi,lo = np.unravel_index(np.argmax(scores),scores.shape)
                assert observed["hod_zone"][0] == float(high[hi]) and observed["lod_zone"][1] == float(low[lo])
                error = abs(float(scores[hi,lo])-observed["predictive_rectangle_mass"])
                max_mass_error = max(max_mass_error,error)
                assert error < 1e-12 and observed["cpi_context_mode"] == kind
                count += 1
            ready_queries += 1
        print("CPI replay",kind,count,flush=True)
    assert count == 9270 and ready_queries == 4635 and baseline_count == 3102
    result = dict(experiment_id=EXP,matched_outputs_recomputed=count,ready_model_queries=ready_queries,
        baseline022_exact_all_rows=baseline_count,monthly_matrix_checks=monthly_checks,
        max_rectangle_mass_error=max_mass_error,max_leaf_weight_error=max_weight_error,
        holdout_price_rows_read=0,feature_verification_sha256=sha("results/CPI_CONTEXT_V51_FEATURE_VERIFICATION.json"),
        disclosure="Forest fitting/core Scott replay shared; masks, imputation, support targets, leaf weights, bandwidth, candidate grid and CDF scores independently reconstructed.")
    immutable_result(f"results/{EXP}_CPI_VERIFICATION.json",result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode",choices=("source","replay"),required=True)
    parser.add_argument("--source-freeze",required=True)
    args = parser.parse_args()
    if args.mode == "source":
        result = source_audit(args.source_freeze)
    else:
        proof = read("results/CPI_CONTEXT_V51_FEATURE_VERIFICATION.json")
        assert proof["source_phase_a_freeze"] == args.source_freeze
        from threadpoolctl import threadpool_limits
        with threadpool_limits(limits=1):
            result = replay_audit()
    print(json.dumps(result,indent=2))


if __name__ == "__main__":
    main()



