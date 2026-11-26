"""Report only completed and independently audited prior-extrema clock v52."""
import json
from pathlib import Path
import sys
from collections import Counter
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.evaluation.metrics import evaluate, block_ci
from scripts.report_honest_v11 import hits

ROOT = Path(__file__).resolve().parents[1]
EXP = "EXP-20261126-059"
STEM = "MIDNIGHT_PRIOR_EXTREMA_CLOCK_V52"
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
    replay = read(f"results/{EXP}_CLOCK_VERIFICATION.json")
    source = read("results/PRIOR_EXTREMA_CLOCK_V52_FEATURE_VERIFICATION.json")
    assert replay["matched_outputs_recomputed"] == 9270 and replay["baseline022_exact_all_rows"] == 3102
    assert source["rows_reconstructed"] == 4130 and not source["scores_read"]
    assert generic["rows_verified"] == 12408 and generic["forecasts_verified"] == 12360
    rows = {wm:{kind:read(f"data/processed/{EXP}_midnight_clock_{kind}__clock_context_{wm}_journal.json")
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
            recorded = next(r for r in run["results"] if r["width_model"] == wm and r["model"] == f"clock_{kind}__clock_context")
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
    fm = read("data/manifests/prior_extrema_clock_features_v52.json")
    examples = [r for r in read(fm["output"]) if r["mode"] == "midnight" and "2019-01-01" <= r["session"] <= "2024-12-31"]
    assert len(examples) == 1551
    available = sum(r["features"]["prior_extrema_clock_available"] == 1 for r in examples)
    reasons = dict(Counter(r["prior_extrema_clock_reason"] for r in examples if r["features"]["prior_extrema_clock_available"] == 0))
    lines = ["# Previous closed-session extrema-bar clocks — v52","",
        "Primary contrast: values minus quality, with the same three dimensions and missingness.",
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
        f"Prior clock context available on {available}/1551 validation sessions; reasons when absent: {json.dumps(reasons,sort_keys=True)}.",
        "The actual previous open calendar session is selected before quality and ends no later than the current calendar start. No older-good or matching-contract backfill is used.",
        "Both phases are ranks of the first exact five-minute extremal bars: (index+0.5)/N across active slots. They are not tick timestamps or an intrabar ordering claim.",
        "Source reconstruction checks all 4,130 legacy snapshots, seven allowlisted source columns after footer reserve fencing, complete same-contract coherent OHLC grids, pauses, first ties and own-publication source fences.",
        "Source/calendar early-close certification, nominal receipt, inherited quality/ATR admission and adjustment limitations remain.",
        replay["disclosure"],
        "Quality minus blank diagnoses availability/missingness information; blank minus baseline diagnoses extra dimensions. Values minus baseline alone cannot identify clock content.",
        "Validation has been repeatedly consulted. Paired circular block intervals (10 sessions, 2000 repetitions, seed 271828) are exploratory and not corrected for adaptive selection.",
        "Thirty percent remains a research target. No width change, production activation, model grid or post-negative convention search follows this bounded experiment."]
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

