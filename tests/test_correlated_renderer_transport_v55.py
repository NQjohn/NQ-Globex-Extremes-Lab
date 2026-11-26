"""Invented transport records; no historical feature/source reads."""
import hashlib
import json
from dataclasses import dataclass
from datetime import datetime, timezone

import numpy as np
import pytest

from scripts import run_correlated_renderer_v55 as transport


@dataclass(frozen=True)
class Decision:
    resolved: bool
    index: tuple


class FakeModel:
    def forecast(self, history, current, cap):
        return {'cap': cap, 'unchanged': True}

    def audit(self, session, cutoff):
        return {'session': session, 'cutoff': cutoff, 'both_caps': {
            'W1': Decision(True, (1, 2)), 'W2': Decision(False, (0, 0))},
            'grid': np.array([[.25, .75]]), 'rho': np.float64(.3)}


def test_sidecar_binds_complete_pair_before_first_return_once_and_keeps_output(tmp_path):
    path = tmp_path/'invented.jsonl'
    model = transport.AuditedModel(FakeModel(), path)
    current = {'session': '2022-01-03', 'cutoff': datetime(2022, 1, 3, tzinfo=timezone.utc)}
    assert model.forecast([], current, 'W2') == {'cap': 'W2', 'unchanged': True}
    first = path.read_bytes()
    envelope = json.loads(first)
    assert set(envelope['audit']['both_caps']) == {'W1', 'W2'}
    canonical = json.dumps(envelope['audit'], sort_keys=True, separators=(',', ':'), allow_nan=False)
    assert envelope['audit_sha256'] == hashlib.sha256(canonical.encode()).hexdigest()
    model.forecast([], current, 'W1')
    assert path.read_bytes() == first
    with pytest.raises(FileExistsError):
        transport.AuditedModel(FakeModel(), path)


def test_nonfinite_diagnostic_stops_before_forecast_can_escape(tmp_path):
    class Broken(FakeModel):
        def audit(self, *args):
            return {'rho': float('nan')}
    path = tmp_path/'broken.jsonl'
    model = transport.AuditedModel(Broken(), path)
    with pytest.raises(ValueError):
        model.forecast([], {'session': '2022-01-03', 'cutoff': 1}, 'W1')
    assert path.read_bytes() == b''


def test_implementation_gate_rejects_before_feature_access(tmp_path, monkeypatch):
    relative = 'configs/midnight_correlated_renderer_v55.json'
    path = tmp_path/relative
    path.parent.mkdir()
    path.write_bytes(b'{"implementation_only":true}')
    monkeypatch.setattr(transport, 'ROOT', tmp_path)
    monkeypatch.setattr(transport.subprocess, 'check_output', lambda *a, **k: path.read_bytes())
    with pytest.raises(ValueError, match='Implementation phase'):
        transport.preflight(relative, 'invented')


@pytest.mark.parametrize('which', ['python', 'package'])
def test_environment_mismatch_stops_before_any_source_or_feature_access(tmp_path, monkeypatch, which):
    relative = 'configs/midnight_correlated_renderer_v55.json'
    path = tmp_path/relative
    path.parent.mkdir()
    config = {'implementation_only': False, 'python_version': transport.sys.version.split()[0],
              'package_versions': {'invented-package': 'frozen-version'}}
    if which == 'python':
        config['python_version'] = '0.0.0'
    path.write_text(json.dumps(config), encoding='utf-8')
    monkeypatch.setattr(transport, 'ROOT', tmp_path)
    monkeypatch.setattr(transport.subprocess, 'check_output', lambda *a, **k: path.read_bytes())
    monkeypatch.setattr(transport.importlib.metadata, 'version', lambda name: 'different-version')
    with pytest.raises(ValueError, match='Frozen Python|Frozen package'):
        transport.preflight(relative, 'invented')
