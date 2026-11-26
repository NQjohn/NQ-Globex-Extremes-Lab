"""Frozen research preflight and private support hashes, before publication."""
from datetime import date, datetime
import hashlib
import importlib.metadata
import json
from pathlib import Path
import re
import subprocess
import sys

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
CONFIG = 'configs/midnight_fed_policy_context_v54.json'
EXP = 'EXP-20261126-061'
METHODS = ['fed_baseline', 'fed_blank', 'fed_quality', 'fed_values']
LEVEL = 'conditional dated-primary-text documentary support'
PUBLIC_PATHS = {'external_verification': 'results/FED_POLICY_SOURCE_GLOBAL_VERIFICATION_V54.json',
                'feature_audit': 'results/FED_POLICY_CONTEXT_V54_INDEPENDENT_AUDIT.json',
                'feature_audit_bindings': 'data/manifests/fed_policy_context_feature_audit_bindings_v54.json'}
PACKAGES = {'numpy', 'scipy', 'pandas', 'scikit-learn', 'threadpoolctl'}
REFERENCES = {'data/processed/EXP-20261125-022_midnight_smooth_scott__deviations_'+cap+'_journal.json' for cap in ('W1', 'W2')}
REQUIRED_CODE = {'scripts/run_fed_policy_context_v54.py', 'tests/test_fed_policy_prediction_transport_v54.py',
 'src/models/fed_policy_context_v54.py', 'src/models/smooth_rectangle_v12.py', 'src/models/indicator_research.py',
 'src/features/fed_policy_context_v54.py', 'src/data/fed_policy_v54.py', 'experiments/run_extensions_v7.py',
 'src/models/extension_distributions.py', 'src/prediction/zones.py', 'src/cli.py',
 'scripts/audit_fed_policy_context_v54.py', 'tests/test_audit_fed_policy_context_v54.py',
 'docs/FED_POLICY_CONTEXT_BUILD_V54_PROTOCOL.md', 'docs/MIDNIGHT_FED_POLICY_CONTEXT_V54_PROTOCOL.md'}
META = {'training_samples', 'calibration_samples', 'training_latest_end', 'model_fit_cutoff', 'fallback'}
FEATURE_SETS = {'fed_policy_context': ['base', 'market', 'external', 'path', 'liquidity', 'deviations', 'fed_policy_context']}
FEATURE_COLUMNS = ['fed_policy_available', 'fed_policy_target_upper_pct', 'fed_policy_change_age_days']
FACTORIES = {'fed_'+kind: {'module':'src.models.fed_policy_context_v54', 'class':'FedPolicyContextRectangle',
                         'kwargs':{'kind':kind}} for kind in ('baseline','blank','quality','values')}


def source_metadata(value, cutoff=None):
    if not isinstance(value, dict) or set(value) != META:
        raise ValueError('Exact original source metadata required')
    for key in ('training_samples', 'calibration_samples'):
        if isinstance(value[key], (bool, np.bool_)) or not isinstance(value[key], (int, np.integer)) or value[key] < 0:
            raise ValueError('Invalid source sample count')
    if type(value['fallback']) is not bool:
        raise ValueError('Invalid source fallback flag')
    times = {}
    for key in ('training_latest_end', 'model_fit_cutoff'):
        item = value[key]
        if item is None and key == 'model_fit_cutoff':
            continue
        if not isinstance(item, (datetime, pd.Timestamp)):
            raise ValueError('Typed aware source lineage required')
        stamp = pd.Timestamp(item)
        if pd.isna(stamp) or stamp.tzinfo is None or (cutoff is not None and stamp > pd.Timestamp(cutoff)):
            raise ValueError('Invalid/future source lineage')
        times[key] = stamp
    if 'model_fit_cutoff' in times and times['training_latest_end'] > times['model_fit_cutoff']:
        raise ValueError('Source training exceeds fit cutoff')
    return safe(value)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def safe(value):
    if isinstance(value, dict):
        return {str(k): safe(v) for k, v in value.items()}
    if isinstance(value, (tuple, list)):
        return [safe(v) for v in value]
    if isinstance(value, np.generic):
        return safe(value.item())
    if isinstance(value, (date, datetime)):
        return value.isoformat()
    return value


def canonical_array(value):
    array = np.ascontiguousarray(np.asarray(value, dtype='<f8'))
    if not np.all(np.isfinite(array)):
        raise ValueError('Nonfinite original source support')
    return {'shape': list(array.shape), 'dtype': '<f8', 'sha256': sha(array.tobytes(order='C'))}


def support_snapshot(model, cutoff=None):
    columns = list(model.model.columns)
    if not columns or len(set(columns)) != len(columns) or not all(isinstance(c, str) for c in columns):
        raise ValueError('Effective source columns required')
    y, w, prob = np.asarray(model.y), np.asarray(model.w), np.asarray(model.prob)
    if w.ndim != 1 or y.shape != (len(w), 2) or prob.shape != (4,) or not 0 < len(w) <= 504:
        raise ValueError('Original source shape contract')
    return {'columns': columns, 'y': canonical_array(y), 'w': canonical_array(w),
            'prob': canonical_array(prob), 'source_meta': source_metadata(model.meta, cutoff)}


class SupportTransport:
    def __init__(self, model, method, path):
        self.wrapped, self.method, self.path = model, method, path
        self.seen = {}
        with path.open('x', encoding='utf-8', newline='\n'):
            pass

    def __getattr__(self, name):
        return getattr(self.wrapped, name)

    def forecast(self, history, current, width_model):
        prediction = self.wrapped.forecast(history, current, width_model)
        key = (current['session'], current['cutoff'])
        latent = support_snapshot(self.wrapped, current['cutoff'])
        encoded = json.dumps(latent, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()
        signature = sha(encoded)
        if key in self.seen:
            if self.seen[key] != signature:
                raise ValueError('Latent source changed between publication caps')
        else:
            record = {'schema': 'FED_POLICY_SUPPORT_V54', 'method': self.method,
                      'session': current['session'], 'cutoff': safe(current['cutoff']),
                      'latent': latent, 'latent_sha256': signature}
            with self.path.open('a', encoding='utf-8', newline='\n') as stream:
                stream.write(json.dumps(record, separators=(',', ':'), allow_nan=False)+'\n')
                stream.flush()
                import os
                os.fsync(stream.fileno())
            self.seen[key] = signature
        return prediction


def bound_json(item):
    path = (ROOT/item['path']).resolve()
    if not path.is_relative_to(ROOT.resolve()):
        raise ValueError('Bound artifact escapes workspace')
    raw = path.read_bytes()
    if sha(raw) != item['sha256']:
        raise ValueError('Bound public metadata drift')
    return json.loads(raw)


def preflight(relative, freeze):
    if relative != CONFIG or not isinstance(freeze, str) or not re.fullmatch('[0-9a-f]{40}', freeze):
        raise ValueError('Exact declared config and full final freeze required')
    raw = (ROOT/relative).read_bytes()
    if raw != subprocess.check_output(['git', 'show', freeze+':'+relative], cwd=ROOT):
        raise ValueError('Predictive config differs from frozen Git bytes')
    cfg = json.loads(raw)
    if cfg['implementation_only'] is not False or cfg['global_source_audit_passed'] is not True:
        raise ValueError('Predictive implementation/source gate remains closed')
    if (cfg.get('feature_sets') != FEATURE_SETS or cfg.get('feature_columns') != FEATURE_COLUMNS
            or cfg.get('model_factories') != FACTORIES):
        raise ValueError('Exact frozen feature/control mapping required')
    if (cfg['experiment_id'] != EXP or cfg['evaluation_start'] != '2019-01-01'
            or cfg['evaluation_end'] != '2024-12-31' or cfg['holdout_start'] != '2025-01-01'
            or cfg['width_models'] != ['W1', 'W2'] or cfg['train_window'] != 504 or cfg['min_train'] != 60
            or cfg['methods_by_mode'] != {'midnight': METHODS} or cfg['promote_to_production'] is not False
            or cfg['control_predictive_mass_abs_tolerance'] != 1e-12):
        raise ValueError('Fixed historical study changed')
    if sys.version.split()[0] != cfg['python_version']:
        raise ValueError('Frozen Python runtime differs')
    if set(cfg['package_versions']) != PACKAGES or not REQUIRED_CODE <= set(cfg['frozen_code_hashes']):
        raise ValueError('Complete frozen dependency/code inventory required')
    for package, version in cfg['package_versions'].items():
        if importlib.metadata.version(package) != version:
            raise ValueError('Frozen package version differs')
    for name, digest in cfg['frozen_code_hashes'].items():
        path = (ROOT/name).resolve()
        if not path.is_relative_to(ROOT.resolve()):
            raise ValueError('Frozen source escapes workspace')
        source = path.read_bytes()
        if sha(source) != digest or source != subprocess.check_output(['git', 'show', freeze+':'+name], cwd=ROOT):
            raise ValueError('Frozen executable source drift: '+name)
    # Public source approval is decoded before any parent/feature payload.
    for role, path in PUBLIC_PATHS.items():
        if cfg[role]['path'] != path:
            raise ValueError('Exact public metadata path required: '+role)
    qa = bound_json(cfg['external_verification'])
    if (qa.get('global_audit_passed') is not True or qa.get('conditional_r1_documentary_review_passed') is not True
            or qa.get('schema') != 'FED_POLICY_SOURCE_GLOBAL_VERIFICATION_V54' or qa.get('evidence_level') != LEVEL):
        raise ValueError('External conditional source proof is not admitted')
    feature_audit = bound_json(cfg['feature_audit'])
    if (feature_audit.get('schema') != 'FED_POLICY_CONTEXT_INDEPENDENT_AUDIT_V54'
            or feature_audit.get('audit_passed') is not True or feature_audit.get('errors') != []
            or feature_audit.get('global_verification_sha256') != cfg['external_verification']['sha256']
            or feature_audit.get('evidence_level') != LEVEL
            or feature_audit.get('freeze_commit') != cfg['source_phase_a_freeze']
            or feature_audit.get('counts', {}).get('rows') != 4130
            or feature_audit.get('counts', {}).get('midnight_rows') != 2065
            or feature_audit.get('counts', {}).get('validation_rows') != 1551):
        raise ValueError('Complete independent feature audit required')
    from scripts.audit_fed_policy_context_v54 import preflight as source_preflight
    source_binding = cfg['feature_audit_bindings']
    binding, source_qa = source_preflight(ROOT, source_binding['path'], source_binding['sha256'])
    if (source_qa != qa or binding.get('freeze_commit') != cfg['source_phase_a_freeze']
            or binding.get('inputs', {}).get('global_verification') != cfg['external_verification']):
        raise ValueError('Source audit QA/freeze binding differs')
    expected = {'feature_input': 'data/processed/fed_policy_context_examples_v54.json',
                'feature_manifest': 'data/manifests/fed_policy_context_features_v54.json',
                'feature_groups_file': 'configs/fed_policy_context_feature_groups_v54.json'}
    digest_fields = {'feature_input': 'feature_input_sha256', 'feature_manifest': 'feature_manifest_sha256',
                     'feature_groups_file': 'feature_groups_sha256'}
    for role, path in expected.items():
        source_role = {'feature_input':'features', 'feature_manifest':'feature_manifest', 'feature_groups_file':'feature_groups'}[role]
        if binding['inputs'].get(source_role) != {'path':path, 'sha256':cfg[digest_fields[role]]}:
            raise ValueError('Source audit feature binding differs')
        if cfg[role] != path or sha((ROOT/path).read_bytes()) != cfg[digest_fields[role]]:
            raise ValueError('Fixed historical feature artifact drift')
    if (cfg['reference_manifest'] != 'data/manifests/EXP-20261125-022.json'
            or set(cfg['reference_journal_sha256']) != REFERENCES):
        raise ValueError('Exact original022 reference inventory required')
    reference = bound_json({'path': cfg['reference_manifest'], 'sha256': cfg['reference_manifest_sha256']})
    for path, digest in cfg['reference_journal_sha256'].items():
        if sha((ROOT/path).read_bytes()) != digest:
            raise ValueError('Prefrozen original022 journal drift')
        matches = [r for r in reference['journals'] if r['file'].replace('\\', '/') == path]
        if len(matches) != 1 or matches[0]['sha256'] != digest:
            raise ValueError('Original022 reference declaration differs')
    if ((ROOT/f'results/{EXP}.json').exists() or (ROOT/f'data/manifests/{EXP}.json').exists()
            or list((ROOT/'data/processed').glob(EXP+'*_journal.json'))
            or list((ROOT/'data/processed').glob(EXP+'*_support.jsonl'))):
        raise FileExistsError('Preserve earlier result, journals or support attempt')
    return cfg


def main():
    if len(sys.argv) != 3:
        raise ValueError('Usage: runner declared_config verified_final_freeze')
    preflight(sys.argv[1], sys.argv[2])
    from experiments import run_extensions_v7 as runner
    original = runner.make_model
    def traced_factory(method, columns, cfg):
        model = original(method, columns, cfg)
        path = ROOT/'data/processed'/f'{EXP}_{method}_support.jsonl'
        return SupportTransport(model, method, path)
    runner.make_model = traced_factory
    runner.main()


if __name__ == '__main__':
    main()
