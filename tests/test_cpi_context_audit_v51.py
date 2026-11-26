"""Synthetic-only checks for CPI replay controls, reporting and verifier wiring."""
from copy import deepcopy
import sys
from types import SimpleNamespace
import pandas as pd
import pytest

from scripts import audit_cpi_context_v51 as audit
from scripts import report_cpi_context_v51 as report
from scripts import verify_midnight_target30_v9 as generic


def test_quality_zeros_age_and_rate_while_preserving_every_missing_value():
    original = {"features":{"legacy":4.,"cpi_available":1.,"cpi_initial_release_age_days":12.,"cpi_headline_yoy_pct":2.7}}
    untouched = deepcopy(original)
    quality = audit.independent_mask(original,"quality")
    assert quality["features"] == {"legacy":4.,"cpi_available":1.,"cpi_initial_release_age_days":0.,"cpi_headline_yoy_pct":0.}
    assert audit.independent_mask(original,"baseline")["features"] == {"legacy":4.}
    assert audit.independent_mask(original,"blank")["features"] == {"legacy":4.,**{k:None for k in audit.FIELDS}}
    original["features"]["cpi_initial_release_age_days"] = None
    assert audit.independent_mask(original,"quality")["features"]["cpi_initial_release_age_days"] is None
    original["features"]["cpi_initial_release_age_days"] = 12.
    assert original == untouched


def test_baseline_comparison_removes_only_new_CPI_and_method_identity():
    reference = dict(session="2024-01-02",hod=100.,lod=90.,future_hod=None,training_valid=False,
        feature_set="smooth_scott__deviations",model_family="smooth_scott",feature_groups=["deviations"],
        legacy_external_date="2024-01-01",hod_zone=[99.,101.],lod_zone=[89.,91.])
    augmented = {**reference,"feature_set":"cpi_baseline__cpi_context","model_family":"cpi_baseline",
        "feature_groups":["deviations","cpi_context"],"cpi_available_at":"2024-01-02T00:00:00-05:00",
        "cpi_global_audit_passed":True,"cpi_context_mode":"baseline","cpi_evidence_level":"conditional"}
    assert audit.baseline_row(reference) == audit.baseline_row(augmented)
    augmented["training_valid"] = True
    assert audit.baseline_row(reference) != audit.baseline_row(augmented)


def test_source_mode_delegates_to_separate_independent_auditor(monkeypatch):
    calls = []
    def source(**kwargs):
        calls.append(kwargs)
        return {"scores_read":False,"rows_reconstructed":2065}
    monkeypatch.setitem(sys.modules,"scripts.audit_cpi_feature_lineage_v51",SimpleNamespace(source_audit=source))
    result = audit.source_audit("a"*40)
    assert calls == [{"source_freeze":"a"*40}]
    assert result["scores_read"] is False


def test_replay_requires_completed_result_before_constructing_model(monkeypatch):
    import src.models.smooth_rectangle_v12 as smooth
    monkeypatch.setattr(audit,"read",lambda path:(_ for _ in ()).throw(FileNotFoundError(path)))
    monkeypatch.setattr(smooth,"SmoothRectangle",lambda *a,**k:(_ for _ in ()).throw(AssertionError("Premature model construction")))
    with pytest.raises(FileNotFoundError,match="EXP-20261126-058"):
        audit.replay_audit()


def test_058_generic_dispatch_and_own_available_fence(monkeypatch):
    manifest = {"feature_manifest":"data/manifests/cpi_context_features_v51.json"}
    fm = {"schema":"synthetic"}
    wanted = (fm,[{"session":"synthetic"}])
    monkeypatch.setattr(generic,"read",lambda _:fm)
    monkeypatch.setitem(sys.modules,"scripts.audit_cpi_feature_lineage_v51",
        SimpleNamespace(verify_feature_lineage=lambda m,f:(wanted if m is manifest and f is fm else None)))
    assert generic.verify_features(manifest) == wanted
    assert generic.CONFIGS["EXP-20261126-058"] == "configs/midnight_cpi_context_v51_frozen.json"
    assert "cpi_available_at" in generic.TIME_FIELDS
    assert "cpi_initial_release_date" not in generic.TIME_FIELDS
    assert "cpi_version_event_date" not in generic.TIME_FIELDS
    with pytest.raises(AssertionError):
        generic.check_fences({"cpi_available_at":"2024-02-02T01:00Z"},pd.Timestamp("2024-02-02T00:00Z"),"synthetic")


def test_report_missing_forecast_and_unknown_truth_are_failures():
    rows = [
        {"session":"2024-01-02","hod":100.,"lod":90.,"hod_zone":[99.,101.],"lod_zone":[89.,91.]},
        {"session":"2024-01-03","hod":None,"lod":None,"hod_zone":[99.,101.],"lod_zone":[89.,91.]},
        {"session":"2024-01-04","hod":100.,"lod":90.,"hod_zone":None,"lod_zone":None},
    ]
    reference = deepcopy(rows)
    reference[0]["hod_zone"] = [101.,102.]
    result = report.comparison(rows,reference)
    assert result["sessions"] == 3 and result["gained_successes"] == 1 and result["lost_successes"] == 0
    assert result["joint_delta"] == 1/3
    assert report.REFERENCES["W1"] == ("EXP-20261125-022","smooth_scott__deviations")
    assert report.REFERENCES["W2"] == ("EXP-20261126-054","residual_curve_values__fixed_curve_context")

