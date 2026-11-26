"""Synthetic-only independent all-pairs CLOSE audit tests; no real price I/O."""
from copy import deepcopy
from types import SimpleNamespace
import numpy as np
import pandas as pd
import pyarrow as pa
import pytest
from scripts import audit_close_drawdown_v53 as audit


def row(session="2024-03-11",mode="midnight",atr=10.):
    cut = pd.Timestamp(session+"T00:00",tz="America/New_York").tz_convert("UTC")
    return dict(session=session,mode=mode,cutoff=cut,contract="SYN",atr=atr,valid=False,
                training_valid=False,hod=None,lod=None,features={"legacy":1.})


def bars(current=None,closes=None):
    current = current or row()
    times = pd.date_range(current["cutoff"]-pd.Timedelta(hours=6),periods=72,freq="5min")
    values = np.repeat(100.,72) if closes is None else np.asarray(closes)
    return pd.DataFrame(dict(timestamp=times,available_at=times+pd.Timedelta(minutes=5),
                             contract="SYN",close=values))


@pytest.mark.parametrize("path,expected", [
    ([100.,103.,101.,108.,102.],(.6,.8)),
    ([102.,108.,101.,103.,100.],(.8,.6)),
    ([100.,100.,100.],(0.,0.)),
    ([100.,101.,102.],(0.,.2)),
    ([102.,101.,100.],(.2,0.)),
])
def test_all_pairs_order_flat_monotone_and_range(path,expected):
    actual = audit.quadratic_excursions(path,10.)
    assert actual == expected
    assert max(actual) == (max(path)-min(path))/10.


def test_not_intrabar_or_session_open_excursion():
    current = row()
    frame = bars(current)
    # No open/high/low input exists; first completed CLOSE is already100.
    f,m = audit.independent_context(frame,current)
    assert f == dict(zip(audit.FIELDS,[1.,0.,0.]))
    assert m["close_drawdown_source_latest"] == current["cutoff"]
    assert m["close_drawdown_grid_end"] == current["cutoff"]-pd.Timedelta(minutes=5)


@pytest.mark.parametrize("session", ["2024-03-11","2024-11-04"])
@pytest.mark.parametrize("unit", ["us","ns"])
def test_DST_and_source_units_exact(session,unit):
    current = row(session)
    frame = bars(current)
    frame["timestamp"] = frame["timestamp"].dt.as_unit(unit)
    frame["available_at"] = frame["available_at"].dt.as_unit(unit)
    f,m = audit.independent_context(frame,current)
    assert f[audit.FIELDS[0]] == 1.
    assert m["close_drawdown_grid_start"].tz_convert("America/New_York").hour == 18


def test_nanosecond_offset_is_not_rounded():
    current = row()
    frame = bars(current)
    frame["timestamp"] = frame["timestamp"].dt.as_unit("ns")
    frame.loc[0,"timestamp"] += pd.Timedelta(nanoseconds=1)
    f,m = audit.independent_context(frame,current)
    assert f[audit.FIELDS[0]] == 0. and m["close_drawdown_reason"] == "incomplete_or_non_grid_prefix"


@pytest.mark.parametrize("change,reason", [
    (lambda d:d.iloc[:-1],"incomplete_or_non_grid_prefix"),
    (lambda d:pd.concat([d,d.iloc[:1]],ignore_index=True),"duplicate_source_bars"),
    (lambda d:d.assign(available_at=d.timestamp+pd.Timedelta(minutes=4)),"availability_not_barend"),
    (lambda d:d.assign(close=np.nan),"invalid_close_prices"),
    (lambda d:d.assign(close=0.),"invalid_close_prices"),
])
def test_quality_failures_keep_missing_values(change,reason):
    current = row()
    f,m = audit.independent_context(change(bars(current)),current)
    assert f == dict(zip(audit.FIELDS,[0.,None,None]))
    assert m["close_drawdown_reason"] == reason


def test_current_midnight_and_foreign_contract_price_poison_not_read():
    current = row()
    frame = bars(current)
    future = frame.iloc[:1].copy().astype({"close":object})
    future["timestamp"] = current["cutoff"]
    future["available_at"] = current["cutoff"]+pd.Timedelta(minutes=5)
    future["close"] = "DO NOT DECODE"
    foreign = frame.iloc[:1].copy().astype({"close":object})
    foreign["contract"] = "OTHER"
    foreign["close"] = "DO NOT DECODE"
    f,_ = audit.independent_context(pd.concat([frame,future,foreign],ignore_index=True),current)
    assert f == dict(zip(audit.FIELDS,[1.,0.,0.]))


def test_late_last_bar_cannot_be_replaced():
    current = row()
    frame = bars(current).astype({"close":object})
    frame.loc[71,"available_at"] = current["cutoff"]+pd.Timedelta(minutes=5)
    frame.loc[71,"close"] = "DO NOT DECODE"
    f,m = audit.independent_context(frame,current)
    assert f[audit.FIELDS[0]] == 0. and m["close_drawdown_bar_count"] == 71


@pytest.mark.parametrize("atr",[None,False,True,0.,-1.,np.nan,np.inf])
def test_ATR_admission_before_close_access(atr):
    current = row(atr=atr)
    frame = bars().astype({"close":object})
    frame["close"] = "DO NOT DECODE"
    f,m = audit.independent_context(frame,current)
    assert f == dict(zip(audit.FIELDS,[0.,None,None]))
    assert m["close_drawdown_reason"] == "invalid_original_ATR"
    assert m["close_drawdown_bar_count"] is None


def test_no_current_truth_or_quality_gate():
    class Poison(dict):
        def __getitem__(self,key):
            if key in ("hod","lod","future_hod","future_lod","valid","training_valid","anchor","observed"):
                raise AssertionError("Current outcome or unrelated price input accessed")
            return super().__getitem__(key)
        def get(self,key,default=None):
            return self[key] if key in self else default
    f,_ = audit.independent_context(bars(),Poison(row()))
    assert f[audit.FIELDS[0]] == 1.


def test_globex_is_missing_before_ATR_or_bar_columns():
    current = row(mode="globex_open",atr="not inspected")
    f,m = audit.independent_context(pd.DataFrame({"unrelated":[object()]}),current)
    assert f == dict(zip(audit.FIELDS,[0.,None,None]))
    assert m["close_drawdown_reason"] == "not_midnight"
    assert m["close_drawdown_bar_count"] is None


def test_numeric_normalization_failure_is_not_clipped():
    current = row(atr=np.nextafter(0.,1.))
    frame = bars(current,np.linspace(1.,1e308,72))
    f,m = audit.independent_context(frame,current)
    assert f[audit.FIELDS[0]] == 0.
    assert m["close_drawdown_reason"] == "nonfinite_normalized_excursion"
    assert m["close_drawdown_grid_complete"] is True
    assert m["close_drawdown_available_at"] == current["cutoff"]


def test_footer_rejection_precedes_any_close_decode_and_reads_only4():
    schema = pa.schema([(n,pa.timestamp("us",tz="UTC") if n in ("timestamp","available_at") else pa.float64())
                        for n in audit.SOURCE_COLUMNS])
    decoded = []
    def factory(maximum,nulls=0):
        stats = SimpleNamespace(has_min_max=True,null_count=nulls,min=pd.Timestamp("2024-01-01T00:00Z"),max=maximum)
        group = SimpleNamespace(column=lambda _:SimpleNamespace(statistics=stats))
        metadata = SimpleNamespace(row_group=lambda _:group,num_rows=72)
        def read(columns):
            decoded.append(columns)
            assert columns == audit.SOURCE_COLUMNS
            return pa.Table.from_pandas(bars(),preserve_index=False)
        return SimpleNamespace(schema_arrow=schema,num_row_groups=1,metadata=metadata,read=read)
    with pytest.raises(ValueError,match="Reserve"):
        audit.fenced_source("synthetic",factory=lambda _:factory(audit.FENCE))
    with pytest.raises(ValueError,match="footer"):
        audit.fenced_source("synthetic",factory=lambda _:factory(pd.Timestamp("2024-01-02T00:00Z"),1))
    assert not decoded
    frame,_ = audit.fenced_source("synthetic",factory=lambda _:factory(pd.Timestamp("2024-01-02T00:00Z")))
    assert list(frame.columns) == audit.SOURCE_COLUMNS and decoded == [audit.SOURCE_COLUMNS]


def test_source_freeze_guard_before_any_files(monkeypatch):
    monkeypatch.setattr(audit,"read",lambda _:(_ for _ in ()).throw(AssertionError("Premature I/O")))
    with pytest.raises(ValueError,match="freeze"):
        audit.source_audit("bad")


def test_legacy_drift_rejected():
    current = row()
    augmented = deepcopy(current)
    f,m = audit.independent_context(bars(current),current)
    augmented["features"].update(f)
    augmented.update(m)
    augmented["valid"] = True
    with pytest.raises(AssertionError):
        audit.verify_rows([current],[augmented],bars(current))


def test_masks_preserve_known_zeros_and_missingness_without_mutation():
    original = {"features":dict(zip(audit.FIELDS,[1.,.5,0.]))}
    before = deepcopy(original)
    assert audit.independent_mask(original,"quality")["features"] == dict(zip(audit.FIELDS,[1.,0.,0.]))
    assert audit.independent_mask(original,"blank")["features"] == dict(zip(audit.FIELDS,[None,None,None]))
    assert audit.independent_mask(original,"baseline")["features"] == {}
    assert original == before


@pytest.mark.parametrize("windows",[False,True])
def test_060_dispatch_normalizes_both_path_spellings_without_mutation(monkeypatch,windows):
    from scripts import verify_midnight_target30_v9 as generic
    canonical="data/processed/close_drawdown_examples_v53.json"
    spelling=canonical.replace("/","\\") if windows else canonical
    manifest={"feature_manifest":"data/manifests/close_drawdown_features_v53.json","feature_input":spelling}
    fm={"output":spelling}
    saved=deepcopy((manifest,fm))
    calls=[]
    monkeypatch.setattr(generic,"read",lambda _:fm)
    def lineage(m,f):
        calls.append((m,f))
        assert m["feature_input"]==f["output"]==canonical
        if not windows:
            assert m is manifest and f is fm
        return f,["synthetic"]
    monkeypatch.setattr(audit,"verify_feature_lineage",lineage)
    _,eligible=generic.verify_features(manifest)
    assert eligible==["synthetic"] and calls
    assert (manifest,fm)==saved


def test_060_own_provenance_fence_rejects_future_grid_metadata():
    from scripts import verify_midnight_target30_v9 as generic
    assert generic.CONFIGS["EXP-20261126-060"]=="configs/midnight_close_drawdown_v53.json"
    assert all("close_drawdown_"+k in generic.TIME_FIELDS for k in ("source_latest","available_at","grid_start","grid_end"))
    with pytest.raises(AssertionError):
        generic.check_fences({"close_drawdown_grid_end":"2024-03-11T04:05Z"},pd.Timestamp("2024-03-11T04:00Z"),"synthetic")

