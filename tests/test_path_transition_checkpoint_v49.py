"""Synthetic-only transport tests; never open production inputs or run EXP057."""
import copy
import json
import pickle
import random
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from scripts.run_path_transition_checkpoint_v49 import (
    CheckpointProxy, build_identity, fingerprint, json_bytes, file_sha, MODEL_SHA256,
)
from src.models.path_transition_v49 import PathTransitionRectangle
from tests.test_path_transition_v49 import model_fixture


IDENTITY = {'format': 'synthetic-test', 'experiment_id': 'EXP-SYNTHETIC',
            'versions': {'synthetic': '1'}, 'files': {'fixture': 'abc'}}


class Poison(dict):
    def __getitem__(self, key):
        raise AssertionError('Unclosed future read')

    def get(self, *args):
        raise AssertionError('Unclosed future read')

    def __reduce_ex__(self, protocol):
        raise AssertionError('Immutable archive entered checkpoint pickle')


class ToyModel:
    """Stable pickle class exercising monthly state, both RNGs and typed outputs."""
    kind = 'markov'

    def __init__(self):
        self.rows = [Poison()]
        self.by_session = {'future': Poison()}
        self.month = None
        self.last_cut = None
        self.calls = 0
        self.support = None

    def forecast(self, history, current, cap):
        self.calls += 1
        self.last_cut = current['cutoff']
        if self.month != current['session'][:7]:
            self.month = current['session'][:7]
            self.support = np.array([np.random.random(), random.random()])
        return {'array': self.support.copy(), 'timestamp': current['cutoff'],
                'scalar': np.float64(np.random.random() + random.random()),
                'cap': cap, 'calls': self.calls}


def toy_queries(n=25):
    for cut in pd.date_range('2019-01-22', periods=n, tz='America/New_York'):
        yield [], {'session': str(cut.date()), 'cutoff': cut, 'mode': 'midnight'}


def seed():
    random.seed(24)
    np.random.seed(73)


def run(model, queries):
    return [model.forecast(h, q, cap) for h, q in queries for cap in ['W1', 'W2']]


def compare(left, right):
    assert len(left) == len(right)
    for a, b in zip(left, right):
        assert fingerprint(a) == fingerprint(b)


def test_durable_replay_cross_month_both_caps_rng_and_typed_responses(tmp_path):
    queries = list(toy_queries())
    seed()
    expected = run(ToyModel(), queries)
    seed()
    first = CheckpointProxy(ToyModel(), tmp_path / 'own', IDENTITY, [])
    run(first, queries[:13])  # 3 complete publications beyond durable boundary.
    assert first.completed == 10
    pointer = json.loads((tmp_path / 'own/CURRENT.json').read_text())
    saved = pickle.loads((tmp_path / 'own' / pointer['snapshot']).read_bytes())
    assert 'rows' not in saved['state'] and 'by_session' not in saved['state']
    np.random.seed(999)
    random.seed(999)
    fresh = ToyModel()
    immutable_rows = fresh.rows
    resumed = CheckpointProxy(fresh, tmp_path / 'own', IDENTITY, [])
    actual = run(resumed, queries)
    resumed.finish()
    compare(expected, actual)
    assert fresh.rows is immutable_rows
    assert isinstance(actual[0]['timestamp'], pd.Timestamp)
    assert isinstance(actual[0]['array'], np.ndarray)
    assert isinstance(actual[0]['scalar'], np.float64)
    assert resumed.completed == 20
    assert len(list((tmp_path / 'own').glob('snapshot-*.pickle'))) == 2


def test_original_model_monthly_forest_library_resume_exact(tmp_path):
    history, q, original = model_fixture(180)
    archive = original[:-1]
    queries = []
    # Use a separate immutable archive row per publication; closed synthetic
    # payloads are legal donors. A sentinel strictly beyond all queries stays
    # unread and must not be serialized.
    template = original[-1]
    for cut in pd.date_range('2019-01-22', periods=12, tz='America/New_York'):
        query = copy.deepcopy(q)
        query.update(session=str(cut.date()), cutoff=cut, end=cut + pd.Timedelta(hours=2))
        for key in ['hod', 'lod', 'future_hod', 'future_lod', 'true_extension_state', 'training_valid']:
            query.pop(key, None)
        row = copy.deepcopy(template)
        offset = cut - row['header']['cutoff']
        row['header'].update({k: query[k] for k in ['session', 'cutoff', 'end']})
        row['known_initial']['source_latest'] = cut
        row['private_future']['available_at'] = query['end']
        for block, private in zip(row['calendar']['future_blocks'], row['private_future']['blocks']):
            block['start'] += offset
            block['end'] += offset
            private['source_latest'] = block['end']
        archive.append(row)
        queries.append((history, query))
    future = copy.deepcopy(archive[-1])
    future['header'].update(session='2019-12-01', cutoff=pd.Timestamp('2019-12-01', tz='America/New_York'),
                            end=pd.Timestamp('2019-12-01T02:00', tz='America/New_York'))
    future['known_initial'] = Poison()
    future['private_future'] = Poison()
    archive.append(future)
    expected_model = PathTransitionRectangle(['x'], 'markov', archive_rows=archive)
    expected = run(expected_model, queries)
    first = CheckpointProxy(PathTransitionRectangle(['x'], 'markov', archive_rows=archive),
                            tmp_path / 'actual', IDENTITY, ['x'])
    run(first, queries[:10])
    fresh = PathTransitionRectangle(['x'], 'markov', archive_rows=archive)
    fresh_rows = fresh.rows
    resumed = CheckpointProxy(fresh, tmp_path / 'actual', IDENTITY, ['x'])
    actual = run(resumed, queries)
    resumed.finish()
    compare(expected, actual)
    assert fresh.rows is fresh_rows
    assert fresh.month == expected_model.month == '2019-02'
    assert fresh.baseline.model.month == expected_model.baseline.model.month
    assert fingerprint(fresh.library) == fingerprint(expected_model.library)
    assert fresh.last_cut == expected_model.last_cut


@pytest.mark.parametrize('changed', ['identity', 'snapshot', 'pointer', 'owner'])
def test_tamper_or_mismatch_aborts_before_pickle(tmp_path, monkeypatch, changed):
    directory = tmp_path / 'own'
    first = CheckpointProxy(ToyModel(), directory, IDENTITY, [])
    run(first, list(toy_queries(10)))
    identity = copy.deepcopy(IDENTITY)
    if changed == 'identity':
        identity['versions']['synthetic'] = '2'
    elif changed == 'snapshot':
        pointer = json.loads((directory / 'CURRENT.json').read_text())
        path = directory / pointer['snapshot']
        path.write_bytes(path.read_bytes() + b'corrupt')
    elif changed == 'pointer':
        pointer = json.loads((directory / 'CURRENT.json').read_text())
        pointer['identity_hash'] = 'incorrect'
        (directory / 'CURRENT.json').write_bytes(json_bytes(pointer))
    else:
        (directory / 'owner.json').write_text('{}')
    def forbidden(*args, **kwargs):
        raise AssertionError('pickle called before integrity/identity rejection')
    monkeypatch.setattr(pickle, 'loads', forbidden)
    with pytest.raises(ValueError):
        CheckpointProxy(ToyModel(), directory, identity, [])


def test_order_replay_changed_query_and_no_backdated_results(tmp_path):
    queries = list(toy_queries(11))
    first = CheckpointProxy(ToyModel(), tmp_path / 'own', IDENTITY, [])
    run(first, queries[:10])
    for cap in ['W2']:
        proxy = CheckpointProxy(ToyModel(), tmp_path / 'own', IDENTITY, [])
        with pytest.raises(ValueError, match='order'):
            proxy.forecast(*queries[0], cap)
    proxy = CheckpointProxy(ToyModel(), tmp_path / 'own', IDENTITY, [])
    altered = {**queries[0][1], 'known_new_field': 1}
    with pytest.raises(ValueError, match='replay query'):
        proxy.forecast([], altered, 'W1')
    proxy = CheckpointProxy(ToyModel(), tmp_path / 'own', IDENTITY, [])
    run(proxy, queries[:10])
    with pytest.raises(ValueError, match='backdated'):
        proxy.forecast(*queries[0], 'W1')
    incomplete = CheckpointProxy(ToyModel(), tmp_path / 'partial', IDENTITY, [])
    incomplete.forecast(*queries[0], 'W1')
    assert not (tmp_path / 'partial/CURRENT.json').exists()
    with pytest.raises(ValueError, match='inside a publication'):
        incomplete.finish()


def test_missing_pointer_unowned_directory_and_source_hash_guard(tmp_path):
    directory = tmp_path / 'unowned'
    directory.mkdir()
    (directory / 'snapshot-fake.pickle').write_bytes(b'untrusted')
    with pytest.raises(ValueError, match='own-created'):
        CheckpointProxy(ToyModel(), directory, IDENTITY, [])
    own = tmp_path / 'own'
    proxy = CheckpointProxy(ToyModel(), own, IDENTITY, [])
    run(proxy, list(toy_queries(10)))
    (own / 'CURRENT.json').unlink()
    with pytest.raises(ValueError, match='pointer missing'):
        CheckpointProxy(ToyModel(), own, IDENTITY, [])
    model_dir = tmp_path / 'src/models'
    model_dir.mkdir(parents=True)
    (model_dir / 'path_transition_v49.py').write_text('changed source')
    config = tmp_path / 'config.json'
    config.write_text('{}')
    with pytest.raises(ValueError, match='source hash'):
        build_identity(tmp_path, config)
    assert file_sha(Path(__file__).resolve().parents[1] / 'src/models/path_transition_v49.py') == MODEL_SHA256


def test_fingerprint_alias_independent_and_future_publication_rejected(tmp_path):
    row = {'x': [1., np.nan], 'cut': pd.Timestamp('2019-01-01', tz='America/New_York')}
    assert fingerprint([row, row]) == fingerprint([copy.deepcopy(row), copy.deepcopy(row)])
    proxy = CheckpointProxy(ToyModel(), tmp_path / 'own', IDENTITY, [])
    query = {'session': '2025-01-01', 'cutoff': pd.Timestamp('2025-01-01', tz='America/New_York'), 'mode': 'midnight'}
    with pytest.raises(ValueError, match='publication'):
        proxy.forecast([], query, 'W1')


def test_future_payload_fenced_before_key_serialization(tmp_path):
    proxy = CheckpointProxy(ToyModel(), tmp_path / 'own', IDENTITY, [])
    _, query = next(toy_queries(1))
    class FutureRow(dict):
        def __getitem__(self, key):
            if key == 'end':
                return query['cutoff'] + pd.Timedelta(hours=1)
            raise AssertionError('Future labels accessed')

        def items(self):
            raise AssertionError('Future payload fingerprinted')
    with pytest.raises(ValueError, match='Future history'):
        proxy.forecast([FutureRow()], query, 'W1')
    with pytest.raises(ValueError, match='publication_query'):
        proxy.forecast([], {**query, 'hod': Poison()}, 'W1')


def test_interrupted_pointer_replace_keeps_old_complete_snapshot(tmp_path, monkeypatch):
    import scripts.run_path_transition_checkpoint_v49 as module
    queries = list(toy_queries(21))
    seed()
    expected = run(ToyModel(), queries)
    seed()
    proxy = CheckpointProxy(ToyModel(), tmp_path / 'own', IDENTITY, [])
    run(proxy, queries[:10])
    old = (tmp_path / 'own/CURRENT.json').read_bytes()
    write = module.atomic_write
    def interrupted(path, raw):
        if path.name == 'CURRENT.json':
            raise OSError('synthetic crash before pointer commit')
        return write(path, raw)
    with monkeypatch.context() as patch:
        patch.setattr(module, 'atomic_write', interrupted)
        with pytest.raises(OSError, match='synthetic crash'):
            run(proxy, queries[10:20])
    assert (tmp_path / 'own/CURRENT.json').read_bytes() == old
    resumed = CheckpointProxy(ToyModel(), tmp_path / 'own', IDENTITY, [])
    assert resumed.completed == 10
    compare(expected, run(resumed, queries))
    resumed.finish()
