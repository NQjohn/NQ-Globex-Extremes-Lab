from copy import deepcopy

import pytest

from src.visualization.pine_export import forecast_line


@pytest.fixture
def row():
    # Synthetic fixture for adapter validation only, never a research prediction.
    return dict(session="2024-12-27", cutoff="2024-12-27T05:00:00+00:00",
                end="2024-12-27T22:00:00+00:00", mode="midnight",
                feature_set="leaf_forest__liquidity", contract="NQH5", valid=True,
                anchor=20000., atr=300., width_cap=50.,
                hod_zone=[20100., 20150.], lod_zone=[19800., 19850.],
                hod=20999., lod=19001.)


def test_exact_forecasts_no_outcomes(row):
    fields = forecast_line(row).split(";")
    assert fields[:4] == ["B", "1735275600000", "1735336800000", "NQH2025"]
    assert list(map(float, fields[4:11])) == [20000, 300, 50, 20100, 20150, 19800, 19850]
    other = deepcopy(row)
    other.update(hod=-123, lod=987654, future_hod=111, true_extension_state=3)
    assert forecast_line(row) == forecast_line(other)


def test_missing_forecast_preserved(row):
    row.update(valid=False, anchor=None, hod_zone=None, lod_zone=None)
    fields = forecast_line(row).split(";")
    assert len(fields) == 12
    assert fields[4:11] == [""] * 7
    assert fields[-1] == "missing"


@pytest.mark.parametrize("patch", [
    {"session": "2025-01-02"}, {"end": "2025-01-02T22:00:00+00:00"},
    {"hod_zone": [20100.1, 20150.]}, {"hod_zone": [20100., 20150.25]},
    {"lod_zone": [19850., 19800.]}, {"width_cap": 100},
    {"feature_set": "another_model"}, {"anchor": float("nan")},
])
def test_guardrails(row, patch):
    row.update(patch)
    with pytest.raises(ValueError):
        forecast_line(row)


def test_single_digit_contract_year(row):
    row.update(session="2019-01-02", cutoff="2019-01-02T05:00:00+00:00",
               end="2019-01-02T22:00:00+00:00", contract="NQH9")
    assert forecast_line(row).split(";")[3] == "NQH2019"
