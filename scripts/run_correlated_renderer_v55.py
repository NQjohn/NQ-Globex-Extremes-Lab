"""Hash-bound preflight then unchanged historical runner; reserve remains closed."""
import hashlib
import json
import dataclasses
import importlib.metadata
from datetime import date, datetime
import os
from pathlib import Path
import subprocess
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def audit_safe(value):
    if dataclasses.is_dataclass(value):
        return audit_safe(dataclasses.asdict(value))
    if isinstance(value, dict):
        return {str(k): audit_safe(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [audit_safe(v) for v in value]
    if isinstance(value, np.ndarray):
        return audit_safe(value.tolist())
    if isinstance(value, np.generic):
        return audit_safe(value.item())
    if isinstance(value, (date, datetime)):
        return value.isoformat()
    return value


class AuditedModel:
    """Persist complete prepublication two-cap diagnostics without changing forecasts."""
    def __init__(self, model, path):
        self.model, self.path = model, path
        self.seen = set()
        # Exclusive creation forbids silently appending to a prior failed run.
        with path.open('x', encoding='utf-8'):
            pass

    def __getattr__(self, name):
        return getattr(self.model, name)

    def forecast(self, history, current, width_model):
        prediction = self.model.forecast(history, current, width_model)
        key = (current['session'], current['cutoff'])
        if key not in self.seen:
            audit = audit_safe(self.model.audit(*key))
            encoded = json.dumps(audit, sort_keys=True, separators=(',', ':'), allow_nan=False)
            envelope = {'audit': audit, 'audit_sha256': hashlib.sha256(encoded.encode()).hexdigest()}
            with self.path.open('a', encoding='utf-8') as stream:
                stream.write(json.dumps(envelope, separators=(',', ':'), allow_nan=False)+'\n')
                stream.flush()
                os.fsync(stream.fileno())
            self.seen.add(key)
        return prediction


def preflight(config_path, freeze):
    config_path = Path(config_path)
    if config_path.is_absolute() or config_path.as_posix() != 'configs/midnight_correlated_renderer_v55.json':
        raise ValueError('Only declared v55 config')
    relative = config_path.as_posix()
    frozen = subprocess.check_output(['git', 'show', freeze+':'+relative], cwd=ROOT)
    working = (ROOT/config_path).read_bytes()
    # Config bytes are frozen exactly; no broad normalization or repairs.
    if working != frozen:
        raise ValueError('Config differs from frozen Git bytes')
    cfg = json.loads(working)
    if cfg['implementation_only'] is not False:
        raise ValueError('Implementation phase cannot run')
    if sys.version.split()[0] != cfg['python_version']:
        raise ValueError('Frozen Python version differs')
    for package, version in cfg['package_versions'].items():
        if importlib.metadata.version(package) != version:
            raise ValueError('Frozen package version differs: '+package)
    if (cfg['experiment_id'] != 'EXP-20261126-062' or cfg['holdout_start'] != '2025-01-01'
            or cfg['evaluation_start'] != '2019-01-01' or cfg['evaluation_end'] != '2024-12-31'
            or cfg['width_models'] != ['W1', 'W2'] or cfg['train_window'] != 504 or cfg['min_train'] != 60
            or cfg['promote_to_production'] is not False):
        raise ValueError('Frozen study bounds changed')
    expected = {
        'feature_input': 'data/processed/market_math_examples_v8.json',
        'feature_manifest': 'data/manifests/market_math_features_v8.json',
        'feature_groups_file': 'configs/market_math_feature_groups_v8.json',
    }
    for field, path in expected.items():
        if cfg[field] != path:
            raise ValueError('Unexpected input path')
    hashes = {
        expected['feature_input']: cfg['feature_input_sha256'],
        expected['feature_manifest']: cfg['feature_manifest_sha256'],
        expected['feature_groups_file']: cfg['feature_groups_working_sha256'],
        cfg['reference_manifest']: cfg['reference_manifest_sha256'],
        **cfg['reference_journal_sha256'],
        **cfg['frozen_source_sha256'],
    }
    for path, digest in hashes.items():
        if sha(ROOT/path) != digest:
            raise ValueError('Hash mismatch: '+path)
    for path in cfg['frozen_source_sha256']:
        if (ROOT/path).read_bytes() != subprocess.check_output(['git', 'show', freeze+':'+path], cwd=ROOT):
            raise ValueError('Source differs from freeze: '+path)
    exp = cfg['experiment_id']
    if ((ROOT/'results'/f'{exp}.json').exists()
            or list((ROOT/'data/processed').glob(exp+'*_journal.json'))
            or list((ROOT/'data/processed').glob(exp+'*_numerical_audit.jsonl'))):
        raise FileExistsError('Preserve existing result/journals; no implicit resume')
    return cfg


def main():
    if len(sys.argv) != 3:
        raise ValueError('Usage: script config_path verified_freeze_commit')
    preflight(sys.argv[1], sys.argv[2])
    from experiments import run_extensions_v7 as runner
    original_factory = runner.make_model
    def audited_factory(method, columns, cfg):
        model = original_factory(method, columns, cfg)
        path = ROOT/'data/processed'/f"{cfg['experiment_id']}_{method}_numerical_audit.jsonl"
        return AuditedModel(model, path)
    runner.make_model = audited_factory
    runner.main()


if __name__ == '__main__':
    main()
