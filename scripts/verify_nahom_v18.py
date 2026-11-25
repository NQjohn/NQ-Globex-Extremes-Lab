"""Reconcile all forecast rows, uncertainty states, metrics and file hashes."""
from pathlib import Path
import sys, json, hashlib
from collections import Counter
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd
from src.evaluation.metrics import evaluate, block_ci
from src.evaluation.level_precision import precision

ROOT = Path(__file__).resolve().parents[1]


def digest(p):
    with p.open('rb') as f: return hashlib.file_digest(f, 'sha256').hexdigest()


def hit(r):
    return all(r.get(s) is not None and r.get(s+'_zone') is not None and
               r[s+'_zone'][0] <= r[s] <= r[s+'_zone'][1] for s in ['hod', 'lod'])


def main():
    dest = ROOT/'results/NAHOM_V18_AUDIT.json'
    if dest.exists(): raise FileExistsError('Immutable audit exists')
    summary = json.loads((ROOT/'results/NAHOM_CONFLUENCE_V18.json').read_text())
    rows = json.loads((ROOT/'data/processed/nahom_confluence_v18_journal.json').read_text())
    paths = json.loads((ROOT/'data/processed/nahom_confluence_v18_reactions.json').read_text())
    mapping = dict(config_sha256='configs/nahom_confluence_v18.json',
        source_sha256='data/processed/databento_5m_all_contracts_2017_2024.parquet',
        snapshots_sha256='data/processed/indicator_examples_v4.json',
        journal_sha256='data/processed/nahom_confluence_v18_journal.json',
        reactions_sha256='data/processed/nahom_confluence_v18_reactions.json',
        native_sha256='data/processed/databento_primary_5s_2017_2024.parquet')
    for key, file in mapping.items(): assert digest(ROOT/file) == summary[key], key
    assert len(rows) == 31020
    for r in rows:
        assert r['session'] < '2025-01-01'
        if r['latest_input']: assert pd.Timestamp(r['latest_input']) <= pd.Timestamp(r['cutoff'])
        for side in ['hod', 'lod']:
            z = r[side+'_zone']
            if z:
                assert 0 <= z[1]-z[0] <= r['width_cap']+1e-9
                assert all(abs(v*4-round(v*4)) < 1e-8 for v in z)
    for key, score in summary['scores'].items():
        group = [r for r in rows if f"{r['mode']}_{r['width_model']}_{r['model']}" == key]
        assert len(group) == 1551
        assert len({r['session'] for r in group}) == len(group)
        assert evaluate(group) == score['coverage']
        assert precision(group) == score['precision']
    assert len(paths) == 12408
    assert len({(p['session'],p['mode'],p['model'],p['side']) for p in paths}) == len(paths)
    for p in paths:
        if 'adverse_lower' in p: assert 0 <= p['adverse_lower'] <= p['adverse_upper']
    for key, value in summary['reactions'].items():
        z = [p for p in paths if f"{p['mode']}_{p['model']}" == key]
        assert len(z) == value['announced_side_opportunities'] == 3102
        assert dict(Counter(p['status'] for p in z)) == value['statuses']
    details = {}
    for mode in ['globex_open', 'midnight']:
        control = [r for r in rows if r['mode']==mode and r['width_model']=='W1' and r['model']=='atp_control']
        snap = [r for r in rows if r['mode']==mode and r['width_model']=='W1' and r['model']=='atp_powell_snap']
        assert [r['session'] for r in control] == [r['session'] for r in snap]
        delta = np.array([hit(s)-hit(c) for s,c in zip(snap,control)], float)
        good = [r for r in control if hit(r)]; days = {r['session'] for r in good}
        selected = [p for p in paths if p['mode']==mode and p['model']=='atp_control' and p['session'] in days]
        details[mode] = dict(snap_minus_control_joint=float(delta.mean()), paired_block_ci95=block_ci(delta),
            successful_control_sessions=len(good),
            successful_session_absolute_center_errors={s:np.quantile([abs(r[s]-sum(r[s+'_zone'])/2) for r in good],[.5,.9,1]).tolist() for s in ['hod','lod']},
            successful_session_reaction_statuses=dict(Counter(p['status'] for p in selected)))
    code = ['src/models/nahom_confluence.py','src/evaluation/level_precision.py',
            'scripts/replay_nahom_confluence_v18.py','scripts/verify_nahom_v18.py']
    result = dict(verified_forecast_rows=len(rows), verified_reaction_rows=len(paths), evaluations=20,
        input_hashes_verified=True, metric_reconciliation=True, final_test_rows_read=0,
        code_sha256={p:digest(ROOT/p) for p in code}, details=details,
        initial_run='NAHOM_CONFLUENCE_V18_INITIAL.json retained; initial contact-gap ordering could overstate post-contact adversity. Audited run isolates these cases; geometric journals identical.')
    dest.write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__': main()
