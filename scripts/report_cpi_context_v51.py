"""Report only completed and independently audited CPI context v51."""
import json
from pathlib import Path
import sys
from collections import Counter
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.evaluation.metrics import evaluate, block_ci
from scripts.report_honest_v11 import hits

ROOT = Path(__file__).resolve().parents[1]
EXP = "EXP-20261126-058"
STEM = "MIDNIGHT_CPI_CONTEXT_V51"
KINDS = ("baseline","blank","quality","values")
REFERENCES = {"W1":("EXP-20261125-022","smooth_scott__deviations"),
              "W2":("EXP-20261126-054","residual_curve_values__fixed_curve_context")}


def read(path):
    return json.loads((ROOT/path).read_text(encoding="utf-8"))


def comparison(rows, reference):
    assert [(r["session"],r["hod"],r["lod"]) for r in rows] == [(r["session"],r["hod"],r["lod"]) for r in reference]
    delta = hits(rows)-hits(reference)
    return dict(sessions=len(rows),gained_successes=int((delta==1).sum()),
        lost_successes=int((delta==-1).sum()),
        changed_zones=sum((a["hod_zone"],a["lod_zone"]) != (b["hod_zone"],b["lod_zone"]) for a,b in zip(rows,reference)),
        joint_delta=float(delta.mean()),ci95=block_ci(delta))


def save_immutable(path, raw):
    target = ROOT/path
    if target.exists():
        assert target.read_text(encoding="utf-8") == raw, "Existing report differs"
    else:
        target.write_text(raw,encoding="utf-8")


def main():
    run = read(f"results/{EXP}.json")
    generic = read(f"results/{EXP}_VERIFICATION.json")
    replay = read(f"results/{EXP}_CPI_VERIFICATION.json")
    source = read("results/CPI_CONTEXT_V51_FEATURE_VERIFICATION.json")
    assert replay["matched_outputs_recomputed"] == 9270 and replay["baseline022_exact_all_rows"] == 3102
    assert source["rows_reconstructed"] == 2065 and not source["scores_read"]
    assert generic["rows_verified"] == 12408 and generic["forecasts_verified"] == 12360
    rows = {wm:{kind:read(f"data/processed/{EXP}_midnight_cpi_{kind}__cpi_context_{wm}_journal.json")
        for kind in KINDS} for wm in ("W1","W2")}
    all_metrics, annual, future, matched, references = [], [], [], [], []
    for wm in ("W1","W2"):
        exp, method = REFERENCES[wm]
        ref = read(f"data/processed/{exp}_midnight_{method}_{wm}_journal.json")
        assert len(ref) == 1551
        for kind in KINDS:
            rr = rows[wm][kind]
            assert len(rr) == 1551 and all("2019-01-01" <= r["session"] <= "2024-12-31" for r in rr)
            metrics = evaluate(rr)
            recorded = next(r for r in run["results"] if r["width_model"] == wm and r["model"] == f"cpi_{kind}__cpi_context")
            assert metrics == recorded["metrics"]
            all_metrics.append(dict(width_model=wm,method=kind,**metrics))
            references.append(dict(width_model=wm,method=kind,reference_experiment=exp,reference_model=method,**comparison(rr,ref)))
            for year in range(2019,2025):
                annual.append(dict(width_model=wm,method=kind,year=year,**evaluate([r for r in rr if r["session"].startswith(str(year))])))
            future_metrics = evaluate([{**r,"hod":r["future_hod"],"lod":r["future_lod"]} for r in rr])
            assert future_metrics == recorded["future_only_metrics"]
            future.append(dict(width_model=wm,method=kind,**future_metrics))
        for method, reference in (("values","quality"),("quality","blank"),("blank","baseline"),("values","baseline")):
            matched.append(dict(width_model=wm,method=method,reference=reference,
                primary=method=="values" and reference=="quality",**comparison(rows[wm][method],rows[wm][reference])))
    fm = read("data/manifests/cpi_context_features_v51.json")
    examples = [r for r in read(fm["output"]) if r["mode"] == "midnight" and "2019-01-01" <= r["session"] <= "2024-12-31"]
    assert len(examples) == 1551
    available = sum(r["features"]["cpi_available"] == 1 for r in examples)
    assert available == 1551
    reasons = {}  # Unknown required versions abort globally, never become daily absence flags.
    lines = ["# Last-published CPI headline context — v51","",
        "Primary contrast: values minus quality, jointly assessing numeric initial-release age and raw annual rate with identical dimensions/missingness. This is not a rate-only attribution.",
        "All 1,551 eligible 2019–2024 sessions remain; missing forecasts and unknown targets count as failures.",
        "W1 total width 50 points; W2 total 50×anchor/27000, on 0.25 ticks. Final NQ 2025+ remains closed.",
        "The frozen comparison references are 022 Scott/deviations for W1 and 054 residual-curve values for W2.","",
        "| Method | Cap | Forecasts / sessions | HOD % | LOD % | Joint % |",
        "|---|---|---:|---:|---:|---:|"]
    for r in all_metrics:
        lines.append(f'| {r["method"]} | {r["width_model"]} | {r["valid_predictions"]}/1551 | {100*r["hod_accuracy"]:.4f} | {100*r["lod_accuracy"]:.4f} | {100*r["joint_accuracy"]:.4f} |')
    lines += ["","## Matched comparisons","",
        "| Contrast | Cap | Gained / lost | Changed zones | Joint delta pp | CI95 pp |",
        "|---|---|---:|---:|---:|---|"]
    for r in matched:
        ci = r["ci95"]
        lines.append(f'| {r["method"]} − {r["reference"]} | {r["width_model"]} | {r["gained_successes"]} / {r["lost_successes"]} | {r["changed_zones"]} | {100*r["joint_delta"]:+.4f} | [{100*ci[0]:+.4f}; {100*ci[1]:+.4f}] |')
    lines += ["","## Frozen reference comparisons","",
        "| Method | Cap | Reference | Joint delta pp | CI95 pp |","|---|---|---|---:|---|"]
    for r in references:
        ci = r["ci95"]
        lines.append(f'| {r["method"]} | {r["width_model"]} | {r["reference_experiment"]}/{r["reference_model"]} | {100*r["joint_delta"]:+.4f} | [{100*ci[0]:+.4f}; {100*ci[1]:+.4f}] |')
    lines += ["","## Every year, all methods","",
        "| Method | Cap | Year | Sessions | Joint % |","|---|---|---|---:|---:|"]
    for r in annual:
        lines.append(f'| {r["method"]} | {r["width_model"]} | {r["year"]} | {r["sessions"]} | {100*r["joint_accuracy"]:.4f} |')
    lines += ["","## Future-only diagnostic","",
        "| Method | Cap | Sessions | Future HOD % | Future LOD % | Future joint % |","|---|---|---:|---:|---:|---:|"]
    for r in future:
        lines.append(f'| {r["method"]} | {r["width_model"]} | {r["sessions"]} | {100*r["hod_accuracy"]:.4f} | {100*r["lod_accuracy"]:.4f} | {100*r["joint_accuracy"]:.4f} |')
    lines += ["","## Source audit and limits","",
        f"CPI context available on {available}/1551 validation sessions after the global source audit; no per-day availability quarantine is used.",
        "Every release/correction event becomes admissible at the next civil New York midnight. Versions resolve within reference month before selecting the newest reference month; a later correction never resets initial-release age.",
        "The documentary source audit is conditional on officially dated historical content, not forensic publisher bytes, immutable intraday vintages or delivery receipts.",
        "Independent reconstruction verifies every one of the 2,065 original midnight rows, all legacy fields, all 99 event identities and the 2,065 approved joins; all 1,551 validation publications remain.",
        "The availability flag is constant across the approved required cohort. Quality zeros both present numeric age and rate; values minus quality measures their combined contribution.",
        "Calendar/ATR proxy, external vintages, source correction assumptions and repeated exploratory validation remain limitations.",
        replay["disclosure"],
        "Quality minus blank compares the fixed availability/missingness encoding; blank minus baseline diagnoses extra dimensions. Values minus baseline alone cannot identify the age/rate content.",
        "Validation has been repeatedly consulted. Paired circular block intervals (10 sessions, 2000 repetitions, seed 271828) are exploratory and not corrected for adaptive selection.",
        "Thirty percent remains a research target. No width change, production activation, trend/surprise/threshold variant or post-negative tuning follows this bounded experiment."]
    summary = dict(experiment_id=EXP,freeze=run["code_commit"],primary_coverage_denominator=1551,
        primary_contrast="values-quality",all_method_metrics=all_metrics,matched_comparisons=matched,
        frozen_reference_comparisons=references,annual_all_methods=annual,future_only_all_methods=future,
        available_validation_sessions=available,missing_validation_reasons=reasons,
        feature_verification=source,replay_verification=replay,generic_verification=generic,
        final_test_opened=False,production_allowed=False,target30_observed_any_method=any(r["joint_accuracy"]>=.3 for r in all_metrics))
    save_immutable(f"reports/{STEM}.md","\n".join(lines)+"\n")
    save_immutable(f"results/{STEM}_SUMMARY.json",json.dumps(summary,indent=2)+"\n")
    print(json.dumps({"primary":[r for r in matched if r["primary"]],"all_sessions":1551}))


if __name__ == "__main__":
    main()



