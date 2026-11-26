"""Independent audit tests use invented prices/calendars and fake footers only."""
from copy import deepcopy
from types import SimpleNamespace
import numpy as np
import pandas as pd
import pyarrow as pa
import pytest
from scripts import audit_prior_extrema_clock_v52 as audit


def calendar(sid="2024-03-08", start="2024-03-07T23:00Z", periods=3):
    start = pd.Timestamp(start)
    end = start+pd.Timedelta(minutes=5*periods)
    return dict(session=sid,start=start,end=end,segments=[(start,end)],is_open=True,verified=True)


def bars(c=None):
    c = c or calendar()
    times = audit.independent_grid(c)
    return pd.DataFrame(dict(timestamp=times,available_at=times+pd.Timedelta(minutes=5),
        contract=["SYN"]*len(times),open=[100.]*len(times),
        high=[105.,105.,102.][:len(times)],low=[99.,95.,95.][:len(times)],close=[100.]*len(times)))


def prior(c=None):
    c = c or calendar()
    return dict(session=c["session"],mode="globex_open",end=c["end"],contract="SYN",training_valid=True)


def current(c):
    return dict(session=c["session"],mode="midnight",cutoff=c["start"]+pd.Timedelta(minutes=5),
                contract="SYN",valid=False,training_valid=False,hod=None,lod=None)


def test_first_exact_ties_and_flat_values():
    c = calendar()
    p = audit.independent_profile(bars(c),c,prior(c))
    assert p["high_bar_index"] == 0 and p["low_bar_index"] == 1
    assert p["high_tie_bars"] == p["low_tie_bars"] == 2
    assert p["features"][audit.FIELDS[1]] == .5/3
    assert p["features"][audit.FIELDS[2]] == 1.5/3
    flat = bars(c)
    flat[["open","high","low","close"]] = 100.
    p = audit.independent_profile(flat,c,prior(c))
    assert p["available"] and p["high_bar_index"] == p["low_bar_index"] == 0


@pytest.mark.parametrize("unit", ["ns","us"])
def test_unit_equivalence_without_rounding(unit):
    c = calendar()
    source = bars(c)
    source["timestamp"] = source["timestamp"].dt.as_unit(unit)
    source["available_at"] = source["available_at"].dt.as_unit(unit)
    assert audit.independent_profile(source,c,prior(c))["available"]


def test_one_nanosecond_offgrid_is_not_rounded():
    c = calendar()
    source = bars(c)
    source["timestamp"] = source["timestamp"].dt.as_unit("ns")
    source.loc[0,"timestamp"] += pd.Timedelta(nanoseconds=1)
    assert audit.independent_profile(source,c,prior(c))["reason"] == "prior_unexpected_source_bars"


@pytest.mark.parametrize("change,reason", [
    (lambda d:d.iloc[:-1],"prior_grid_incomplete"),
    (lambda d:pd.concat([d,d.iloc[:1]],ignore_index=True),"prior_duplicate_source_bars"),
    (lambda d:d.assign(available_at=d.timestamp+pd.Timedelta(minutes=4)),"prior_bar_availability_invalid"),
    (lambda d:d.assign(high=np.nan),"prior_prices_invalid"),
    (lambda d:d.assign(high=99.),"prior_OHLC_incoherent"),
    (lambda d:d.assign(low=-1.),"prior_prices_invalid"),
])
def test_source_quality_failures(change,reason):
    c = calendar()
    assert audit.independent_profile(change(bars(c)),c,prior(c))["reason"] == reason


def test_late_prices_excluded_before_OHLC_inspection():
    c = calendar()
    source = bars(c).astype({"high":object})
    source.loc[0,"high"] = "unreadable"
    source.loc[0,"available_at"] = c["end"]+pd.Timedelta(minutes=5)
    assert audit.independent_profile(source,c,prior(c))["reason"] == "prior_grid_incomplete"


def test_pause_price_poison_is_ignored():
    c = calendar(periods=6)
    start = c["start"]
    c["segments"] = [(start,start+pd.Timedelta(minutes=10)),(start+pd.Timedelta(minutes=20),c["end"])]
    times = audit.independent_grid(c)
    source = pd.DataFrame(dict(timestamp=times,available_at=times+pd.Timedelta(minutes=5),
        contract="SYN",open=100.,high=101.,low=99.,close=100.))
    pause = source.iloc[:1].copy()
    pause["timestamp"] = start+pd.Timedelta(minutes=10)
    pause["available_at"] = start+pd.Timedelta(minutes=15)
    pause[["open","high","low","close"]] = np.nan
    p = audit.independent_profile(pd.concat([source,pause]),c,prior(c))
    assert p["available"] and p["ignored_pause_bars"] == 1 and p["expected_bars"] == 4


def test_closed_quality_admission_before_source_decode():
    c = calendar()
    p = prior(c)
    p["training_valid"] = False
    poisoned = pd.DataFrame({"unrelated":[object()]})
    result = audit.independent_profile(poisoned,c,p)
    assert result["reason"] == "prior_training_invalid"
    assert result["observed_bars"] is None


def test_prior_labels_and_ATR_not_inputs():
    class Poison(dict):
        def __getitem__(self,key):
            if key in ("hod","lod","future_hod","future_lod","atr","anchor","features"):
                raise AssertionError("Outcome or unused feature accessed")
            return super().__getitem__(key)
        def get(self,key,default=None):
            return self[key] if key in self else default
    c = calendar()
    assert audit.independent_profile(bars(c),c,Poison(prior(c)))["available"]


def test_actual_previous_calendar_chosen_before_quality_without_backfill():
    older = calendar("2024-03-07","2024-03-06T23:00Z")
    latest = calendar()
    now = calendar("2024-03-11","2024-03-10T22:00Z")
    bad = audit.independent_profile(bars(latest),latest,{**prior(latest),"training_valid":False})
    good = audit.independent_profile(bars(older),older,prior(older))
    f,m = audit.independent_context(current(now),[older,latest,now],{older["session"]:good,latest["session"]:bad})
    assert f[audit.FIELDS[0]] == 0
    assert m[audit.PREFIX+"source_session"] == latest["session"]
    assert m[audit.PREFIX+"reason"] == "prior_training_invalid"


def test_unknown_current_target_does_not_disable_context():
    latest = calendar()
    now = calendar("2024-03-11","2024-03-10T22:00Z")
    p = audit.independent_profile(bars(latest),latest,prior(latest))
    f,m = audit.independent_context(current(now),[latest,now],{latest["session"]:p})
    assert f[audit.FIELDS[0]] == 1 and m[audit.PREFIX+"reason"] is None


def test_current_closed_short_session_never_becomes_own_prior():
    now = calendar()
    row = {**current(now),"cutoff":now["end"]+pd.Timedelta(hours=2)}
    class Poison(dict):
        def get(self,*args):
            raise AssertionError("Current closed profile read")
    f,m = audit.independent_context(row,[now],Poison())
    assert f[audit.FIELDS[0]] == 0
    assert m[audit.PREFIX+"reason"] == "publication_outside_open_session"


def test_selection_prior_end_must_not_exceed_current_start():
    actual = calendar()
    now = calendar("2024-03-11","2024-03-10T22:00Z")
    overlaps = calendar("2024-03-09","2024-03-10T21:55Z",periods=2)
    profile = audit.independent_profile(bars(actual),actual,prior(actual))
    f,m = audit.independent_context(current(now),[actual,overlaps,now],{actual["session"]:profile})
    assert f[audit.FIELDS[0]] == 1
    assert m[audit.PREFIX+"source_session"] == actual["session"]


def test_footer_reserve_nulls_and_allowlist_before_decode():
    schema = pa.schema([(name,pa.timestamp("us",tz="UTC") if name in ("timestamp","available_at") else pa.float64())
                        for name in audit.SOURCE_COLUMNS])
    read_calls = []
    def factory(maximum,nulls=0):
        stats = SimpleNamespace(has_min_max=True,null_count=nulls,min=pd.Timestamp("2024-01-01T00:00Z"),max=maximum)
        group = SimpleNamespace(column=lambda index:SimpleNamespace(statistics=stats))
        metadata = SimpleNamespace(row_group=lambda index:group,num_rows=3)
        def read(columns):
            read_calls.append(columns)
            assert columns == audit.SOURCE_COLUMNS
            return pa.Table.from_pandas(bars(),preserve_index=False)
        return SimpleNamespace(schema_arrow=schema,num_row_groups=1,metadata=metadata,read=read)
    with pytest.raises(ValueError,match="Reserve"):
        audit.fenced_source("synthetic",factory=lambda _:factory(audit.FENCE))
    with pytest.raises(ValueError,match="footer"):
        audit.fenced_source("synthetic",factory=lambda _:factory(pd.Timestamp("2024-01-02T00:00Z"),nulls=1))
    assert not read_calls
    frame,n = audit.fenced_source("synthetic",factory=lambda _:factory(pd.Timestamp("2024-01-02T00:00Z")))
    assert list(frame.columns) == audit.SOURCE_COLUMNS and n == 3
    assert read_calls == [audit.SOURCE_COLUMNS]


def test_source_only_bad_freeze_touches_no_files(monkeypatch):
    monkeypatch.setattr(audit,"read",lambda _:(_ for _ in ()).throw(AssertionError("Premature I/O")))
    with pytest.raises(ValueError,match="freeze"):
        audit.source_audit("bad")


def test_masks_copy_and_preserve_missingness():
    row = {"features":dict(zip(audit.FIELDS,[1.,.2,None]))}
    frozen = deepcopy(row)
    assert audit.independent_mask(row,"quality")["features"] == dict(zip(audit.FIELDS,[1.,0.,None]))
    assert audit.independent_mask(row,"blank")["features"] == dict(zip(audit.FIELDS,[None,None,None]))
    assert audit.independent_mask(row,"baseline")["features"] == {}
    assert row == frozen


def test_manual_leaf_weights():
    leaves = np.array([[1,3],[1,4],[2,4]])
    weights = audit.independent_leaf_weights(leaves,np.array([1,4]))
    assert np.array_equal(weights,np.array([.25,.5,.25]))


def test_legacy_drift_is_rejected_before_accepting_feature_cache():
    c = calendar()
    row = {**prior(c),"cutoff":c["start"],"features":{"legacy":1},"valid":True}
    original = [row]
    augmented = deepcopy(original)
    augmented[0]["features"]["legacy"] = 2
    with pytest.raises(AssertionError):
        audit.verify_rows(original,augmented,bars(c),[c])

