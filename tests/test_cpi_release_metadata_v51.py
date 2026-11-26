from unittest.mock import patch
import pytest
from scripts.collect_cpi_release_metadata_v51 import inventory,header_metadata,fetch_metadata


def sample(notice=''):
    return f'<pre>Transmission of material in this release is embargoed until 8:30 a.m. (ET) Wednesday, June 12, 2024 USDL-24-1123 CONSUMER PRICE INDEX - MAY 2024 {notice} The Consumer Price Index for All Urban Consumers SOME_UNPARSEABLE_HEADLINE_NUMBER</pre>'


def test_inventory_publication_budget_before_fetch():
    urls=inventory('<a href="/news.release/archives/cpi_12112024.htm">November2024</a><a href="/news.release/archives/cpi_01152025.htm">December2024</a>')
    assert list(urls)==['2024-12-11']
    with patch('scripts.collect_cpi_release_metadata_v51.requests.get') as request:
        with pytest.raises(ValueError,match='budget'):fetch_metadata('https://www.bls.gov/news.release/archives/cpi_01152025.htm')
        request.assert_not_called()


def test_scope_does_not_certify_first_print_or_create_masks():
    url='https://www.bls.gov/news.release/archives/cpi_06122024.htm'
    data=header_metadata(sample('(NOTE: This news release was reissued for a CPI-W paragraph.)'),url)
    assert data['correction_notice_present'] and data['correction_scope_literals']==['CPI-W']
    assert not data['explicit_text_original_correct_literal'] and not data['first_print_headline_proven']
    assert data['headline_numeric_values_parsed']==0 and not data['historical_availability_mask_created']
    attested=header_metadata(sample('(NOTE: The text version is correct as originally published.)'),url)
    assert attested['explicit_text_original_correct_literal']
    assert not attested['first_print_headline_proven']  # Positive evidence still requires independent review.
