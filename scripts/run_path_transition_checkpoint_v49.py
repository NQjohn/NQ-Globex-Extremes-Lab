"""Durable transport for the ORIGINAL frozen path_markov implementation.

Run instead of (never concurrently with) the original runner:
    python scripts/run_path_transition_checkpoint_v49.py configs/midnight_path_transition_v49.json

No model/runner/config/hyperparameter changes. The original runner still rebuilds
its journals by visiting every publication. Cached calls return original typed
responses; the saved dynamic model state is installed only at the first new call.
Both caps must finish before a publication can be checkpointed (every ten).
The last incomplete group is recomputed after a crash; it was never durable.

Pickle is ONLY for trusted, locally created private checkpoints, never imports or
downloads. Checksums detect accidental corruption, not a hostile local author.
No archive rows/by_session enter pickle. Fresh constructors reattach that input.
Execution receipts distinguish wrapper execution HEAD from frozen model source
identity/last source commit. Existing lost-process incidents are not backfilled.
"""
from __future__ import annotations

import contextlib
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import pickle
import platform
import random
import struct
import subprocess
import sys
import uuid

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
MODEL_SHA256 = '977a49e23580c9cc49b0d185ae5f83c3dab3f28e56d94ecd9baa65782b8419e9'
FORMAT = 'path-transition-checkpoint-v49-1'
EXCLUDED = {'rows', 'by_session'}


def file_sha(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def json_bytes(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def fingerprint(value):
    """Value/type fingerprint independent of pickle memo aliases and dict order."""
    def normalized(v):
        if isinstance(v, pd.Timestamp):
            return ['timestamp', v.isoformat(), str(v.tz)]
        if isinstance(v, np.ndarray):
            if v.dtype.hasobject:
                return ['object-array', str(v.dtype), list(v.shape), normalized(v.tolist())]
            return ['array', v.dtype.str, list(v.shape), sha(np.ascontiguousarray(v).tobytes())]
        if isinstance(v, np.generic):
            return ['numpy-scalar', v.dtype.str, normalized(v.item())]
        if isinstance(v, dict):
            return ['dict', sorted([[normalized(k), normalized(x)] for k, x in v.items()], key=lambda x: json_bytes(x[0]))]
        if isinstance(v, (tuple, list)):
            return [type(v).__name__, [normalized(x) for x in v]]
        if isinstance(v, float):
            return ['float', struct.pack('!d', v).hex()]
        if v is None or isinstance(v, (str, int, bool)):
            return [type(v).__name__, v]
        raise TypeError('Unsupported checkpoint key type: ' + type(v).__name__)
    return sha(json_bytes(normalized(value)))


def build_identity(root, cfg_path):
    """Hash only declared pre-2025 inputs; never discover/open market reserves."""
    root = Path(root).resolve()
    cfg_path = Path(cfg_path).resolve()
    cfg = json.loads(cfg_path.read_text())
    model = root / 'src/models/path_transition_v49.py'
    if file_sha(model) != MODEL_SHA256 or cfg.get('path_transition_model_sha256') != MODEL_SHA256:
        raise ValueError('Frozen model source hash mismatch')
    if cfg['width_models'] != ['W1', 'W2'] or cfg['holdout_start'] != '2025-01-01':
        raise ValueError('Frozen caps/holdout mismatch')
    files = {str(cfg_path.relative_to(root)): file_sha(cfg_path)}
    for key in ['feature_input', 'feature_groups_file', 'feature_manifest', 'archive', 'archive_manifest', 'protocol']:
        path = (root / cfg[key]).resolve()
        path.relative_to(root)
        files[cfg[key]] = file_sha(path)
    for key, expected_key in [('archive', 'path_archive_sha256'), ('archive_manifest', 'path_archive_manifest_sha256')]:
        if files[cfg[key]] != cfg[expected_key]:
            raise ValueError('Frozen ' + key + ' hash mismatch')
    feature_manifest = json.loads((root / cfg['feature_manifest']).read_text())
    archive_manifest = json.loads((root / cfg['archive_manifest']).read_text())
    if feature_manifest['output_sha256'] != files[cfg['feature_input']]:
        raise ValueError('Feature input does not match its manifest')
    if archive_manifest['output_sha256'] != files[cfg['archive']]:
        raise ValueError('Archive input does not match its manifest')
    # Model imports can change behavior too. Pin every local src module and the
    # original runner and wrapper; do not rely solely on the top-level class hash.
    sources = [*sorted((root / 'src').rglob('*.py')), root / 'experiments/run_extensions_v7.py', Path(__file__).resolve()]
    for path in sources:
        files[str(path.relative_to(root))] = file_sha(path)
    versions = {name: importlib.metadata.version(name) for name in
                ['numpy', 'pandas', 'scipy', 'scikit-learn', 'joblib', 'threadpoolctl']}
    return {'format': FORMAT, 'experiment_id': cfg['experiment_id'], 'files': files,
            'versions': versions, 'python': sys.version, 'platform': platform.platform(),
            'machine': platform.machine(), 'byteorder': sys.byteorder,
            'frozen_model_sha256': MODEL_SHA256}, cfg


def atomic_write(path, raw):
    """Flush bytes before replace; a pointer never names a partially written file."""
    path = Path(path)
    temporary = path.with_name(path.name + '.tmp-' + uuid.uuid4().hex)
    try:
        with temporary.open('xb') as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
        if os.name != 'nt':
            fd = os.open(path.parent, os.O_RDONLY)
            try:
                os.fsync(fd)
            finally:
                os.close(fd)
    finally:
        temporary.unlink(missing_ok=True)


@contextlib.contextmanager
def exclusive_run(directory):
    """OS lock survives as a file but is released automatically on process death."""
    directory.mkdir(parents=True, exist_ok=True)
    with (directory / 'run.lock').open('a+b') as stream:
        stream.seek(0)
        if stream.read(1) == b'':
            stream.write(b'0')
            stream.flush()
        stream.seek(0)
        if os.name == 'nt':
            import msvcrt
            msvcrt.locking(stream.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
        try:
            yield
        finally:
            stream.seek(0)
            if os.name == 'nt':
                msvcrt.locking(stream.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                fcntl.flock(stream, fcntl.LOCK_UN)


class CheckpointProxy:
    def __init__(self, model, directory, identity, columns, interval=10):
        if model.kind != 'markov' or interval != 10:
            raise ValueError('Only frozen markov and ten-publication cadence')
        self.model = model
        self.directory = Path(directory)
        self.directory.mkdir(parents=True, exist_ok=True)
        # Symlinks/junction escapes are rejected before trusted pickle access.
        if self.directory.resolve() != self.directory.absolute():
            raise ValueError('Checkpoint path redirects')
        self.identity = {**identity, 'columns': list(columns), 'kind': model.kind}
        self.identity_hash = sha(json_bytes(self.identity))
        self.calls = []
        self.replay = 0
        self.pending = None
        self.last_cut = None
        self.saved_state = None
        self.completed = 0
        marker = self.directory / 'owner.json'
        pointer = self.directory / 'CURRENT.json'
        for path in [marker, pointer]:
            if path.is_symlink() or path.resolve().parent != self.directory.resolve():
                raise ValueError('Checkpoint control file redirects')
        if marker.exists():
            self.owner = json.loads(marker.read_text())
            if self.owner.get('format') != FORMAT or self.owner.get('identity') != self.identity:
                raise ValueError('Checkpoint owner/identity mismatch')
        else:
            if list(self.directory.iterdir()):
                raise ValueError('Not an own-created checkpoint directory')
            self.owner = {'format': FORMAT, 'identity': self.identity, 'token': uuid.uuid4().hex}
            atomic_write(marker, json_bytes(self.owner))
        if pointer.exists():
            p = json.loads(pointer.read_text())
            if p['identity_hash'] != self.identity_hash or p['owner_token'] != self.owner['token']:
                raise ValueError('Checkpoint pointer identity mismatch')
            name = p['snapshot']
            if Path(name).name != name or not name.startswith('snapshot-') or not name.endswith('.pickle'):
                raise ValueError('Unsafe checkpoint snapshot path')
            path = self.directory / name
            if path.resolve().parent != self.directory.resolve() or path.is_symlink():
                raise ValueError('Checkpoint snapshot redirects')
            raw = path.read_bytes()
            if sha(raw) != p['sha256']:
                raise ValueError('Checkpoint snapshot corruption')
            # ALL identity and byte checks above precede pickle execution.
            saved = pickle.loads(raw)
            if saved['identity_hash'] != self.identity_hash or saved['owner_token'] != self.owner['token']:
                raise ValueError('Checkpoint state identity mismatch')
            self.calls = saved['calls']
            self.saved_state = saved['state']
            self.completed = saved['completed']
            if self.completed % 10 or len(self.calls) != self.completed * 2 or EXCLUDED & self.saved_state.keys():
                raise ValueError('Invalid checkpoint publication boundary')
            self.rng = saved['rng']
        elif list(self.directory.glob('snapshot-*')):
            raise ValueError('Checkpoint pointer missing; refuse silent recomputation')

    def __getattr__(self, key):
        return getattr(self.model, key)

    def _record_key(self, history, current, cap):
        cut = pd.Timestamp(current['cutoff'])
        if (cut.tzinfo is None or current['mode'] != 'midnight' or current['session'] >= '2025-01-01'
                or cut >= pd.Timestamp('2025-01-01T00:00Z')):
            raise ValueError('Invalid checkpoint publication')
        # Check temporal headers BEFORE fingerprinting any closed-label payload.
        if any(pd.Timestamp(row['end']) > cut for row in history):
            raise ValueError('Future history cannot enter checkpoint keys')
        if {'hod', 'lod', 'future_hod', 'future_lod', 'true_extension_state', 'training_valid'} & current.keys():
            raise ValueError('Expected original runner publication_query snapshot')
        if self.pending is None:
            if cap != 'W1' or (self.last_cut is not None and cut <= self.last_cut):
                raise ValueError('Publication/cap order mismatch or backdated query')
            self.pending = (cut, fingerprint((history, current)))
        elif cap != 'W2' or (cut, fingerprint((history, current))) != self.pending:
            raise ValueError('Publication/cap order mismatch')
        return fingerprint((self.identity_hash, self.pending, cap))

    def forecast(self, history, current, width_model):
        key = self._record_key(history, current, width_model)
        if self.replay < len(self.calls):
            expected = self.calls[self.replay]
            if key != expected['key']:
                raise ValueError('Checkpoint replay query mismatch')
            response = pickle.loads(expected['response'])
            self.replay += 1
        else:
            if self.saved_state is not None:
                # Keep original fresh immutable input references, restoring all
                # remaining dynamic attributes, including monthly forest/support.
                immutable = {k: self.model.__dict__[k] for k in EXCLUDED}
                self.model.__dict__.clear()
                self.model.__dict__.update(self.saved_state)
                self.model.__dict__.update(immutable)
                random.setstate(self.rng['python'])
                np.random.set_state(self.rng['numpy'])
                self.saved_state = None
            response = self.model.forecast(history, current, width_model)
            raw = pickle.dumps(response, protocol=5)
            self.calls.append({'key': key, 'response': raw})
            self.replay += 1
        if width_model == 'W2':
            self.last_cut = self.pending[0]
            self.pending = None
            # Replayed pairs already exist on disk and must not take snapshots of
            # an unrestored fresh model or increment the durable counter again.
            count = self.replay // 2
            if count > self.completed and count % 10 == 0:
                self._save(count)
        return response

    def _save(self, count):
        state = {k: v for k, v in self.model.__dict__.items() if k not in EXCLUDED}
        saved = {'identity_hash': self.identity_hash, 'owner_token': self.owner['token'],
                 'completed': count, 'calls': self.calls, 'state': state,
                 'rng': {'python': random.getstate(), 'numpy': np.random.get_state()}}
        raw = pickle.dumps(saved, protocol=5)
        name = f'snapshot-{count:06d}-{uuid.uuid4().hex}.pickle'
        path = self.directory / name
        atomic_write(path, raw)
        atomic_write(self.directory / 'CURRENT.json', json_bytes({
            'identity_hash': self.identity_hash, 'owner_token': self.owner['token'],
            'snapshot': name, 'sha256': sha(raw), 'completed': count}))
        self.completed = count

    def finish(self):
        # The unchanged runner may skip a whole method when both immutable
        # completed journals already exist. Such a model receives zero calls.
        if self.pending is not None or (self.replay != 0 and self.replay != len(self.calls)):
            raise ValueError('Runner ended inside a publication or before replay completed')


def main():
    from experiments import run_extensions_v7 as runner
    from threadpoolctl import threadpool_limits
    if len(sys.argv) != 2:
        raise SystemExit('Expected the unchanged frozen config path')
    identity, cfg = build_identity(ROOT, ROOT / sys.argv[1])
    directory = ROOT / 'data/processed/checkpoints' / cfg['experiment_id']
    if not cfg['experiment_id'].startswith('EXP-') or Path(cfg['experiment_id']).name != cfg['experiment_id']:
        raise ValueError('Invalid checkpoint experiment directory')
    # Enforce private ignored storage rather than relying on a caller convention.
    subprocess.run(['git', 'check-ignore', '-q', str(directory / 'probe')], cwd=ROOT, check=True)
    original_factory = runner.make_model
    proxies = []
    def factory(method, columns, config):
        model = original_factory(method, columns, config)
        if method != 'path_markov':
            return model
        key = fingerprint((method, columns))
        proxy = CheckpointProxy(model, directory / key, identity, columns)
        proxies.append(proxy)
        return proxy
    with exclusive_run(directory):
        receipt = {'execution_commit': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
                   'frozen_model_last_source_commit': subprocess.check_output(
                       ['git', 'log', '-1', '--format=%H', '--', 'src/models/path_transition_v49.py'], cwd=ROOT, text=True).strip(),
                   'frozen_model_sha256': MODEL_SHA256, 'identity': identity,
                   'note': 'New durable wrapper execution; no backfilled lost-process checkpoints or model changes.'}
        atomic_write(directory / ('execution-' + uuid.uuid4().hex + '.json'), json_bytes(receipt))
        runner.make_model = factory
        try:
            with threadpool_limits(limits=1):
                runner.main()
            for proxy in proxies:
                proxy.finish()
        finally:
            runner.make_model = original_factory


if __name__ == '__main__':
    main()
