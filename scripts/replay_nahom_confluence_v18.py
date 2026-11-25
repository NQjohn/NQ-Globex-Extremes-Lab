"""Frozen geometric ablations and precision/reaction diagnostics, preholdout only."""
from pathlib import Path
import sys, json, hashlib
from collections import Counter
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pandas as pd
import numpy as np
from src.models.nahom_confluence import completed_ranges, powell_levels, centers
from src.evaluation.metrics import evaluate
from src.evaluation.level_precision import precision, reaction_bounds
from src.prediction.zones import width, zone

ROOT = Path(__file__).resolve().parents[1]


def digest(p):
    with p.open('rb') as f: return hashlib.file_digest(f, 'sha256').hexdigest()


def main():
    dest = ROOT/'results/NAHOM_CONFLUENCE_V18.json'
    journal_path = ROOT/'data/processed/nahom_confluence_v18_journal.json'
    reactions_path = ROOT/'data/processed/nahom_confluence_v18_reactions.json'
    if any(p.exists() for p in [dest, journal_path, reactions_path]):
        raise FileExistsError('Immutable output exists')
    cfgpath = ROOT/'configs/nahom_confluence_v18.json'
    cfg = json.loads(cfgpath.read_text())
    source = ROOT/'data/processed/databento_5m_all_contracts_2017_2024.parquet'
    snapshot = ROOT/'data/processed/indicator_examples_v4.json'
    d = pd.read_parquet(source)
    assert (d.timestamp < pd.Timestamp(cfg['evaluation_end'], tz='UTC')).all()
    references = {}
    for contract, g in d.groupby('contract'):
        g = g.sort_values('timestamp')
        events = powell_levels(g)
        references[contract] = (completed_ranges(g), events,
            np.array([e['available_at'].value for e in events], dtype=np.int64))
    all_examples = json.loads(snapshot.read_text())
    journal = []
    for e in all_examples:
        if not cfg['evaluation_start'] <= e['session'] < cfg['evaluation_end']: continue
        cut = pd.Timestamp(e['cutoff'])
        overnight, events, times = references.get(e['contract'], ([], [], np.array([], dtype=np.int64)))
        lo, hi = np.searchsorted(times, [(cut-pd.Timedelta(hours=24)).value, cut.value], side='right')
        recent = events[lo:hi]
        for w in cfg['widths']:
            for model in cfg['models']:
                row = {k: e[k] for k in ['session', 'cutoff', 'end', 'contract', 'anchor', 'atr', 'hod', 'lod', 'mode']}
                row.update(model=model, width_model=w, hod_zone=None, lod_zone=None, latest_input=None)
                if e['valid']:
                    cap = width(w, e['anchor'])
                    c, latest = centers(model, overnight, recent, cut, cap,
                        cfg['powell_lookback_hours'], cfg['atp_max_age_hours'])
                    if c:
                        assert latest <= cut
                        row.update(hod_zone=zone(c['hod'], cap), lod_zone=zone(c['lod'], cap),
                            width_cap=cap, latest_input=latest.isoformat())
                        for side in ['hod', 'lod']:
                            z = row[side+'_zone']
                            assert z[1]-z[0] <= cap+1e-9 and all(abs(v*4-round(v*4)) < 1e-8 for v in z)
                journal.append(row)
    scores = {}
    for mode in cfg['modes']:
        for w in cfg['widths']:
            for model in cfg['models']:
                rows = [r for r in journal if r['mode'] == mode and r['width_model'] == w and r['model'] == model]
                scores[f'{mode}_{w}_{model}'] = dict(coverage=evaluate(rows), precision=precision(rows, cfg['precision_points']))
    journal_path.write_text(json.dumps(journal, separators=(',', ':'))+'\n')
    print('Geometric ablations finished; evaluating 5s contact paths', flush=True)
    native = ROOT/'data/processed/databento_primary_5s_2017_2024.parquet'
    paths = []
    selected = [r for r in journal if r['width_model'] == cfg['reaction_width'] and r['model'] in cfg['reaction_models']]
    by_session = {}
    for r in selected: by_session.setdefault(r['session'], []).append(r)
    for year in range(2019, 2025):
        bars = pd.read_parquet(native, filters=[('session', '>=', f'{year}-01-01'), ('session', '<', f'{year+1}-01-01')])
        assert (bars.timestamp < pd.Timestamp('2025-01-01', tz='UTC')).all()
        for session, g in bars.groupby('session'):
            for row in by_session.get(session, []):
                future = g[(g.contract == row['contract']) & (g.timestamp >= pd.Timestamp(row['cutoff'])) &
                           (g.timestamp+pd.Timedelta(seconds=5) <= pd.Timestamp(row['end']))].sort_values('timestamp')
                for side in ['hod', 'lod']:
                    base = {k: row[k] for k in ['session', 'mode', 'model', 'contract', 'cutoff']}
                    base['side'] = side
                    z = row[side+'_zone']
                    result = reaction_bounds(future, sum(z)/2, side, row['anchor'], cfg['reaction_points'], cfg['reaction_horizon_minutes']) if z else dict(status='missing_forecast')
                    paths.append(dict(**base, **{k: v for k, v in result.items() if k != 'side'}))
        print(f'{year} complete', flush=True)
    # Preserve absent entire sessions rather than silently dropping them.
    keys = {(p['session'], p['mode'], p['model'], p['side']) for p in paths}
    for row in selected:
        for side in ['hod', 'lod']:
            if (row['session'], row['mode'], row['model'], side) not in keys:
                paths.append(dict(session=row['session'], mode=row['mode'], model=row['model'], side=side,
                                  status='missing_session_bars'))
    reactions_path.write_text(json.dumps(paths, separators=(',', ':'))+'\n')
    reactions = {}
    for mode in cfg['modes']:
        for model in cfg['reaction_models']:
            z = [p for p in paths if p['mode'] == mode and p['model'] == model]
            hit = [p for p in z if p['status'] == 'reaction_observed']
            reactions[f'{mode}_{model}'] = dict(announced_side_opportunities=len(z),
                statuses=dict(Counter(p['status'] for p in z)),
                adverse_quantile_probabilities=[.25, .5, .75, .9],
                adverse_lower_quantiles=np.quantile([p['adverse_lower'] for p in hit], [.25,.5,.75,.9]).tolist() if hit else None,
                adverse_upper_quantiles=np.quantile([p['adverse_upper'] for p in hit], [.25,.5,.75,.9]).tolist() if hit else None,
                within_adverse_budget={str(b):dict(certain=sum(p['adverse_upper'] <= b for p in hit),
                    possible=sum(p['adverse_lower'] <= b for p in hit)) for b in [1,2,3]})
    result = dict(config_sha256=digest(cfgpath), source_sha256=digest(source), snapshots_sha256=digest(snapshot),
        journal_sha256=digest(journal_path), reactions_sha256=digest(reactions_path), native_sha256=digest(native),
        final_test_rows_read=0, scores=scores, reactions=reactions,
        reaction_limitations='5s OHLC; contact-bar target ordering ambiguous; excludes ambiguous cases from adverse quantiles, never from status counts; no fills, PnL or exact trade drawdown; missing print intervals not interpolated',
        flow_status='No audited local trades/MBP; no paid data downloaded')
    dest.write_text(json.dumps(result, indent=2)+'\n')
    for key, value in scores.items():
        c = value['coverage']; print(key, c['fully_successful'], '/', c['sessions'])


if __name__ == '__main__': main()
