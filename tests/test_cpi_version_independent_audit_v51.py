from datetime import datetime

from scripts.audit_cpi_version_ledger_v51 import NY, resolve_metadata


class MetadataOnly(dict):
    def __getitem__(self, key):
        if key == 'headline_yoy_pct':
            raise AssertionError('Chronological join must not inspect numeric payload')
        return super().__getitem__(key)


def event(month, day):
    return MetadataOnly(reference_month=month, event_date=day,
        available_at=day+'T00:00:00-05:00', event_id=month+'@'+day)


def test_independent_join_future_and_old_month_correction():
    old = event('2020-11', '2020-12-11')
    latest = event('2020-12', '2021-01-14')
    old_correction = event('2020-11', '2021-01-16')
    future = event('2021-01', '2021-02-11')
    selected = resolve_metadata([old, latest, old_correction, future], datetime(2021, 1, 20, tzinfo=NY))
    assert selected is latest


def test_independent_join_reissue_changes_version_not_reference():
    first = event('2020-12', '2021-01-14')
    reissue = event('2020-12', '2021-01-20')
    assert resolve_metadata([first, reissue], datetime(2021, 1, 19, tzinfo=NY)) is first
    assert resolve_metadata([first, reissue], datetime(2021, 1, 20, tzinfo=NY)) is reissue
