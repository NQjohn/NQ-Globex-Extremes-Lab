"""Untuned, lagged ATP candidate ablation on existing preholdout cache only."""
from pathlib import Path
import sys, json, hashlib
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pandas as pd
from src.features.nahom import powell_events, atp_levels
from src.prediction.zones import width, zone
from src.evaluation.metrics import evaluate

ROOT = Path(__file__).resolve().parents[1]


def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def main():
    output = ROOT/'results/NAHOM_V17.json'
    if output.exists():
        raise FileExistsError('Immutable result already exists')
    config = ROOT/'configs/nahom_v17.json'
    cfg = json.loads(config.read_text())
    source = ROOT/'data/processed/databento_5m_all_contracts_2017_2024.parquet'
    snapshots = ROOT/'data/processed/indicator_examples_v4.json'
    d = pd.read_parquet(source)
    assert (d.timestamp < pd.Timestamp('2025-01-01', tz='UTC')).all()
    wall = d.timestamp.dt.tz_convert(cfg['window_timezone'])
    d['night'] = wall.dt.strftime('%Y-%m-%d')
    nights = d[wall.dt.hour >= 20]
    ranges = {}
    for (contract, night), g in nights.groupby(['contract', 'night']):
        start = pd.Timestamp(night, tz=cfg['window_timezone'])+pd.Timedelta(hours=20)
        grid = pd.date_range(start, periods=48, freq='5min').tz_convert('UTC')
        if len(g) != 48 or set(g.timestamp) != set(grid):
            continue
        ranges.setdefault(contract, []).append(dict(high=float(g.high.max()), low=float(g.low.min()),
            bar_count=48, available_at=start+pd.Timedelta(hours=4)))
    counts = dict.fromkeys(['bull_ob', 'bear_ob', 'bull_fvg', 'bear_fvg'], 0)
    for _, g in d.groupby('contract'):
        z = powell_events(g.sort_values('timestamp'))
        for key in counts: counts[key] += int(z[key].sum())
    examples = json.loads(snapshots.read_text())
    scores = {}
    for mode in cfg['modes']:
        selected = [e for e in examples if e['mode'] == mode and cfg['evaluation_sessions'][0] <= e['session'] < cfg['evaluation_sessions'][1]]
        for ratio in cfg['ratios']:
            for w in cfg['width_models']:
                rows = []
                for e in selected:
                    cutoff = pd.Timestamp(e['cutoff'])
                    past = [r for r in ranges.get(e['contract'], []) if r['available_at'] <= cutoff
                        and cutoff-r['available_at'] <= pd.Timedelta(hours=cfg['max_range_age_hours'])]
                    row = {k: e[k] for k in ['hod', 'lod', 'anchor', 'atr']}
                    row.update(hod_zone=None, lod_zone=None)
                    if past and e['valid']:
                        r = max(past, key=lambda v: v['available_at'])
                        levels = atp_levels(**r, cutoff=cutoff)
                        suffix = '1_5' if ratio == 1.5 else '2'
                        cap = width(w, e['anchor'])
                        row.update(hod_zone=zone(levels['upper_'+suffix], cap),
                                   lod_zone=zone(levels['lower_'+suffix], cap))
                    rows.append(row)
                scores[f'{mode}_lagged_atp_{ratio}_{w}'] = evaluate(rows)
    result = dict(config_sha256=digest(config), input_sha256=digest(source),
        snapshots_sha256=digest(snapshots), holdout_rows_read=0,
        powell_closed_bar_counts_all_cached_contracts=counts,
        counts_note='Descriptive counts only; overlapping contracts, not independent forecast successes',
        scores=scores, order_flow_status='No audited aggressor trades or MBP-10 input; no flow performance measured')
    output.write_text(json.dumps(result, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(result, indent=2))


if __name__ == '__main__': main()
