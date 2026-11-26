import pytest
from scripts.merge_fed_statement_metadata_v54 import primary_metadata


def test_primary_observed_path_and_query_provenance():
    base = 'https://www.federalreserve.gov/newsevents/pressreleases/monetary20200303a.htm'
    result = primary_metadata(base,'2020-03-03',base+'?utm_source=synthetic')
    assert result['primary_candidate_url'] == base
    assert result['observed_request_url'].endswith('?utm_source=synthetic')
    assert result['query_free_identity_derived'] is True
    assert result['readiness'] is False and result['body_fetched'] is False


@pytest.mark.parametrize('url,day',[
    ('https://www.federalreserve.gov/monetarypolicy/files/monetary20200303a1.pdf','2020-03-03'),
    ('https://www.federalreserve.gov/newsevents/pressreleases/monetary20250129a.htm','2025-01-29'),
    ('https://www.federalreserve.gov/newsevents/pressreleases/monetary20200303a.htm','2020-03-02'),
])
def test_implementation_future_or_private_meeting_date_cannot_substitute(url,day):
    with pytest.raises(ValueError):
        primary_metadata(url,day,url)


def test_canonical_path_cannot_be_synthesized_from_another_observation():
    prefix = 'https://www.federalreserve.gov/newsevents/pressreleases/'
    with pytest.raises(ValueError,match='observed URL'):
        primary_metadata(prefix+'monetary20200303a.htm','2020-03-03',prefix+'monetary20200315a.htm')
