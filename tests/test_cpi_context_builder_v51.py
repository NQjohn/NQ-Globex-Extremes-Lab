"""Synthetic builder/proof artifacts only; no real ledger, CPI capture or fit."""
from copy import deepcopy
from datetime import date, datetime, timedelta
import json
import math
from pathlib import Path

import pytest

import scripts.build_cpi_context_v51 as builder
from src.data.cpi_headline_v51 import NY, admissible_at
from src.features.cpi_context_v51 import COLUMNS, cpi_features


def event(month, initial, day, value='6.1'):
    return dict(event_id=month + '@' + day, reference_month=month,
                initial_release_date=initial, event_date=day,
                available_at=admissible_at(date.fromisoformat(day)).isoformat(),
                headline_yoy_pct=value, terminal_day_proven=True)


def row(day, mode='midnight', **patch):
    cut = datetime.combine(date.fromisoformat(day), datetime.min.time(), NY)
    result = dict(session=day, mode=mode, cutoff=cut.isoformat(), end=(cut + timedelta(hours=17)).isoformat(),
                  contract='NQ_SYNTHETIC', atr=12., anchor=100., valid=True, training_valid=True,
                  hod=111., lod=89., features={'old': 3.}, feature_source_latest=cut.isoformat())
    result.update(patch)
    return result


class FuturePoison(dict):
    def __getitem__(self, key):
        if key == 'headline_yoy_pct':
            raise AssertionError('Future/unselected numeric payload accessed')
        return super().__getitem__(key)


def fixture():
    days = ['2020-03-07', '2020-03-09', '2020-03-10']
    parent = [row(day, mode) for day in days for mode in ['globex_open', 'midnight']]
    parent[-1].update(valid=False, training_valid=False, hod=None, lod=None)
    events = [FuturePoison(event('2020-01', '2020-02-03', '2020-02-03')),
              event('2020-02', '2020-03-06', '2020-03-06', '-0.0'),
              FuturePoison(event('2020-01', '2020-02-03', '2020-03-08', '99.9')),
              event('2020-02', '2020-03-06', '2020-03-09', '6.3'),
              FuturePoison(event('2020-03', '2020-04-10', '2020-04-10'))]
    joins = []
    for day in days:
        chosen = '2020-03-09' if day == '2020-03-10' else '2020-03-06'
        joins.append(dict(session=day, cutoff=row(day)['cutoff'],
                          event_id='2020-02@' + chosen, reference_month='2020-02',
                          initial_release_date='2020-03-06',
                          available_at=admissible_at(date.fromisoformat(chosen)).isoformat(),
                          source_age_days=(date.fromisoformat(day) - date(2020, 3, 6)).days))
    ledger = dict(schema='CPI_VERSION_LEDGER_PRIVATE_V51', readiness=False, events=events, midnight_joins=joins)
    counts = dict(parent_rows=6, midnight_rows=3, validation_rows=3, events=5, selected_initial_releases=3)
    return parent, ledger, counts


def write(root, name, value, raw=False):
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = value if raw else (json.dumps(value, indent=2) + '\n').encode()
    path.write_bytes(payload)
    return builder.sha(payload)


def preflight_fixture(root, gate=True):
    """Public proof fixture can be verified without decoding opaque private bytes."""
    for name in builder.REQUIRED_CODE:
        write(root, name, b'synthetic frozen code\n', raw=True)
    hashes = {name: builder.sha((root / name).read_bytes()) for name in builder.REQUIRED_CODE}
    parent_sha = write(root, builder.INPUT, b'opaque synthetic parent, not decoded by verification', raw=True)
    write(root, builder.PARENT, {'output_sha256': parent_sha})
    write(root, builder.PARENT_GROUPS, {'deviations': ['old']})
    ledger_sha = write(root, builder.LEDGER, b'opaque synthetic private ledger, not JSON', raw=True)
    keys = {'schema': 'CPI_REQUIRED_MIDNIGHT_KEYS_V51', 'source_sha256': {builder.INPUT: parent_sha},
            'rows': [{'synthetic_key': i} for i in range(2065)]}
    midnight_sha = write(root, builder.MIDNIGHTS, keys)
    proof_inputs = {}
    for role in builder.PROOF_INPUT_ROLES:
        name = builder.MIDNIGHTS if role == 'midnights' else 'data/manifests/cpi_synthetic_' + role + '.json'
        digest = midnight_sha if role == 'midnights' else write(root, name, {'synthetic': role})
        proof_inputs[role] = {'path': name, 'sha256': digest}
    proof = dict(schema='CPI_VERSION_LEDGER_PROOF_V51', evidence_level=builder.EVIDENCE,
                 readiness=False, global_audit_passed=False, private_ledger_sha256=ledger_sha,
                 counts={'initial_captures': 108, 'selected_initial_releases': 97,
                         'events': 99, 'catalogue_classifications': 99, 'midnight_joins': 2065},
                 frozen_inputs=proof_inputs)
    proof_sha = write(root, builder.LEDGER_PROOF, proof)
    approved = {item['path']: item['sha256'] for item in proof_inputs.values()}
    approved.update({builder.INPUT: parent_sha, builder.LEDGER: ledger_sha,
                     builder.LEDGER_PROOF: proof_sha, builder.MIDNIGHTS: midnight_sha})
    # Separate frozen corroboration file, not merely a source URL.
    extra = 'data/raw/public_bls_v51/synthetic-proof.tool.json'
    approved[extra] = write(root, extra, {'result': 'synthetic evidence only'})
    qa = dict(schema='CPI_VERSION_LEDGER_GLOBAL_VERIFICATION_V51', global_audit_passed=gate,
              evidence_level=builder.EVIDENCE,
              counts={'initial_captures': 108, 'selected_initial_releases': 97,
                      'events': 99, 'midnight_joins': 2065},
              approved_artifact_sha256=approved)
    write(root, builder.GLOBAL_QA, qa)
    p = dict(schema='CPI_CONTEXT_BUILD_FROZEN_PREFLIGHT_V51', freeze_commit='a' * 40,
             inputs={role: {'path': name, 'sha256': builder.sha((root / name).read_bytes())}
                     for role, name in builder.ROLES.items()},
             frozen_code_hashes=hashes, expected_counts=builder.EXPECTED_COUNTS, outputs=builder.OUTPUTS)
    path = 'results/CPI_CONTEXT_SYNTHETIC_PREFLIGHT.json'
    digest = write(root, path, p)
    return path, digest, p, qa


def refreeze(root, path, p):
    return write(root, path, p)


def refreeze_qa(root, path, p, qa):
    p['inputs']['global_verification']['sha256'] = write(root, builder.GLOBAL_QA, qa)
    return refreeze(root, path, p)


@pytest.mark.parametrize('gate', [False, 1, 'true', None])
def test_external_gate_literal_true_precedes_private_ledger_read(tmp_path, monkeypatch, gate):
    path, digest, _, _ = preflight_fixture(tmp_path, gate)
    original = Path.read_bytes
    def guarded(self):
        if self == (tmp_path / builder.LEDGER):
            raise AssertionError('Private ledger read while source gate pending')
        return original(self)
    monkeypatch.setattr(Path, 'read_bytes', guarded)
    with pytest.raises(ValueError, match='source audit pending'):
        builder.verify_preflight(tmp_path, path, digest)


def test_approved_hash_gate_does_not_decode_numeric_ledger(tmp_path):
    path, digest, _, _ = preflight_fixture(tmp_path)
    p, qa = builder.verify_preflight(tmp_path, path, digest)
    assert qa['global_audit_passed'] is True and p['inputs']['private_ledger']['path'] == builder.LEDGER
    assert (tmp_path / builder.LEDGER).read_bytes().startswith(b'opaque')
    assert not (tmp_path / builder.OUTPUT).exists()


@pytest.mark.parametrize('target', ['private_ledger', 'parent_input', 'required_midnights', 'ledger_proof', 'code', 'evidence'])
def test_raw_corruption_aborts_before_private_ledger_decode(tmp_path, target):
    path, digest, p, qa = preflight_fixture(tmp_path)
    name = p['inputs'][target]['path'] if target in p['inputs'] else (
        next(iter(builder.REQUIRED_CODE)) if target == 'code' else 'data/raw/public_bls_v51/synthetic-proof.tool.json')
    with (tmp_path / name).open('ab') as stream:
        stream.write(b'corruption')
    with pytest.raises(ValueError, match='drift'):
        builder.build_from_preflight(tmp_path, path, digest)
    assert not (tmp_path / builder.OUTPUT).exists()


@pytest.mark.parametrize('change', ['ledger_binding', 'proof_input_binding', 'QA_count', 'QA_evidence', 'preflight_SHA', 'code_missing'])
def test_unapproved_or_incomplete_proof_never_promotes_candidate(tmp_path, change):
    path, digest, p, qa = preflight_fixture(tmp_path)
    if change == 'ledger_binding':
        qa['approved_artifact_sha256'][builder.LEDGER] = '0' * 64
        digest = refreeze_qa(tmp_path, path, p, qa)
    elif change == 'proof_input_binding':
        del qa['approved_artifact_sha256']['data/manifests/cpi_synthetic_classifications.json']
        digest = refreeze_qa(tmp_path, path, p, qa)
    elif change == 'QA_count':
        qa['counts']['midnight_joins'] = 2064
        digest = refreeze_qa(tmp_path, path, p, qa)
    elif change == 'QA_evidence':
        qa['evidence_level'] = 'unconditional_first_print'
        digest = refreeze_qa(tmp_path, path, p, qa)
    elif change == 'code_missing':
        p['frozen_code_hashes'].pop('src/models/cpi_context_v51.py')
        digest = refreeze(tmp_path, path, p)
    else:
        digest = '0' * 64
    with pytest.raises(ValueError):
        builder.verify_preflight(tmp_path, path, digest)
    assert not (tmp_path / builder.OUTPUT).exists()


def test_pending_in_memory_gate_precedes_rows_ledger_and_payloads():
    class Poison:
        def __getattribute__(self, name):
            raise AssertionError('Pending source inspected')
        def __len__(self):
            raise AssertionError('Pending rows inspected')
        def __iter__(self):
            raise AssertionError('Pending events inspected')
    with pytest.raises(ValueError, match='source audit pending'):
        builder.reconstruct(Poison(), Poison(), global_audit_passed=False)
    with pytest.raises(ValueError, match='source audit pending'):
        builder.lazy_events(Poison(), global_audit_passed=False)


def test_midnight_subset_legacy_labels_missingness_and_order_preserved():
    parent, ledger, counts = fixture()
    before = deepcopy(parent)
    output, audit = builder.reconstruct(parent, ledger, global_audit_passed=True, expected_counts=counts)
    assert parent == before and len(output) == 3
    for old, new in zip([r for r in before if r['mode'] == 'midnight'], output):
        for key, value in old.items():
            if key == 'features':
                assert all(new[key][k] == v for k, v in value.items())
            else:
                assert new[key] == value
    assert output[-1]['hod'] is None and output[-1]['training_valid'] is False
    assert all(r['features'][COLUMNS[0]] == 1. for r in output)
    assert [r['features'][COLUMNS[1]] for r in output] == [1., 3., 4.]
    assert math.copysign(1., output[0]['features'][COLUMNS[2]]) == -1.
    assert output[-1]['features'][COLUMNS[2]] == 6.3
    assert audit['globex_open_rows_omitted'] == 3 and audit['distinct_payload_events_called'] == 2
    assert audit['availability_by_year'] == {'2020': {'midnight_rows': 3, 'cpi_available': 3}}
    assert ledger['readiness'] is False


def test_future_release_same_day_and_old_month_payloads_are_not_called():
    parent, ledger, _ = fixture()
    used = set()
    events = builder.lazy_events(ledger['events'], global_audit_passed=True, consumed=used)
    # On the initial publication's date, its 08:30 payload is still future.
    old = event('2020-01', '2020-02-03', '2020-02-03', '6.1')
    future = FuturePoison(event('2020-02', '2020-03-06', '2020-03-06'))
    safe = builder.lazy_events([old, future], global_audit_passed=True)
    f, _ = cpi_features(datetime(2020, 3, 6, tzinfo=NY), safe, global_audit_passed=True)
    assert f[COLUMNS[2]] == 6.1
    f, meta = cpi_features(datetime(2020, 3, 9, tzinfo=NY), events, global_audit_passed=True)
    assert f[COLUMNS[2]] == 0. and meta['cpi_reference_month'] == '2020-02'
    assert used == {'2020-02@2020-03-06'}


@pytest.mark.parametrize('change', ['missing_row', 'order', 'join', 'legacy_collision', 'final', 'unknown_terminal', 'promoted'])
def test_cohort_proof_and_legacy_mutations_abort_whole_build(change):
    parent, ledger, counts = fixture()
    if change == 'missing_row':
        parent.pop()
    elif change == 'order':
        parent = parent[2:] + parent[:2]
    elif change == 'join':
        ledger['midnight_joins'][0]['source_age_days'] = 0
    elif change == 'legacy_collision':
        parent[1]['cpi_reference_month'] = 'untouchable legacy field'
    elif change == 'final':
        parent[1]['session'] = '2025-01-01'
    elif change == 'unknown_terminal':
        ledger['events'][0]['terminal_day_proven'] = False
    else:
        ledger['readiness'] = True
    with pytest.raises(ValueError):
        builder.reconstruct(parent, ledger, global_audit_passed=True, expected_counts=counts)


def test_decimal_conversion_is_deferred_and_selected_invalid_payload_aborts():
    bad = event('2020-02', '2020-03-06', '2020-03-06', 'not a Decimal')
    events = builder.lazy_events([bad], global_audit_passed=True)
    # Metadata loading did not try to repair or decode the literal.
    with pytest.raises(ValueError, match='one-decimal string'):
        cpi_features(datetime(2020, 3, 7, tzinfo=NY), events, global_audit_passed=True)


def test_fixed_outputs_are_immutable_and_cli_requires_build(tmp_path):
    first = builder.immutable_write(tmp_path, builder.OUTPUT, [{'synthetic': True}])
    assert first == builder.sha((tmp_path / builder.OUTPUT).read_bytes())
    with pytest.raises(FileExistsError):
        builder.immutable_write(tmp_path, builder.OUTPUT, [])
    with pytest.raises(SystemExit):
        builder.main(['--preflight', 'synthetic', '--frozen-preflight-sha256', '0' * 64])


def test_preflight_cannot_hash_private_payload_as_code_before_gate(tmp_path):
    path, digest, p, _ = preflight_fixture(tmp_path, False)
    p['frozen_code_hashes'][builder.LEDGER] = p['inputs']['private_ledger']['sha256']
    digest = refreeze(tmp_path, path, p)
    with pytest.raises(ValueError, match='Source payload'):
        builder.verify_preflight(tmp_path, path, digest)


def test_private_ledger_changed_after_gate_is_rehashed_before_decode(tmp_path, monkeypatch):
    path, digest, _, _ = preflight_fixture(tmp_path)
    original = Path.read_bytes
    reads = 0
    def changed_after_hashes(self):
        nonlocal reads
        raw = original(self)
        if self == tmp_path / builder.LEDGER:
            reads += 1
            if reads >= 3:
                return b'{"tampered": "must never be decoded as approved payload"}'
        return raw
    monkeypatch.setattr(Path, 'read_bytes', changed_after_hashes)
    with pytest.raises(ValueError, match='drift before JSON decode'):
        builder.build_from_preflight(tmp_path, path, digest)
    assert not (tmp_path / builder.OUTPUT).exists()
