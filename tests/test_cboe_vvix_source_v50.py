import pytest
from scripts.acquire_cboe_vvix_source_v50 import filter_dates,metadata


def test_date_fence_before_values_and_no_numerical_parsing():
    raw=b'DATE,VVIX\n12/31/2015,NOT_A_NUMBER\n01/04/2016,PRIVATE_A\n01/05/2016,PRIVATE_B\n12/31/2024,PRIVATE_C\n01/01/2025,UNREADABLE_NUMBER\n'
    filtered,headers,dates,stats=filter_dates(raw)
    assert headers==['DATE','VVIX'] and len(dates)==3
    assert b'NOT_A_NUMBER' not in filtered and b'UNREADABLE_NUMBER' not in filtered
    assert stats['out_of_budget_rows_discarded']==2
    assert metadata(raw)[1]['numerical_cells_parsed']==0


def test_wrong_identity_and_duplicate_dates_rejected():
    with pytest.raises(ValueError,match='header'):filter_dates(b'DATE,VIX\n01/04/2016,1\n')
    with pytest.raises(ValueError,match='duplicated'):filter_dates(b'DATE,VVIX\n01/04/2016,A\n01/04/2016,B\n')
