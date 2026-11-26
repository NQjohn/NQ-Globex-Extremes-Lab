"""Independent source OHLC, closed transition, KNN and path-composition audit.

Calendar source and I/O may be shared; transition geometry, exact-tie neighbor
selection and simulation arithmetic here do not call producer helpers.
"""
import hashlib
import json
import math
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
EXP = 'EXP-20261126-057'
INITIAL = 'initial_23:00_60m_gap0m'


def read(name):
    return json.loads((ROOT/name).read_text())


def sha(name):
    with (ROOT/name).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def independent_blocks(header, calendar):
    cut = pd.Timestamp(header['cutoff'])
    previous = cut
    result = []
    for left, right in sorted(calendar['segments'], key=lambda pair: pair[0]):
        t = max(pd.Timestamp(left), cut)
        end = pd.Timestamp(right)
        while t < end:
            boundary = t.tz_convert('America/New_York').floor('h')+pd.Timedelta(hours=1)
            stop = min(boundary.tz_convert('UTC'), end)
            duration = int((stop-t).total_seconds()/60)
            gap = int((t-previous).total_seconds()/60)
            clock = t.tz_convert('America/New_York').strftime('%H:%M')
            result.append(dict(signature=f'{clock}_{duration}m_gap{gap}m', start=t, end=stop))
            previous = stop
            t = stop
    return result


def exact_block(header, records, start, end):
    """Metadata guards precede any OHLC access, using exact instant dictionaries."""
    start, end = pd.Timestamp(start), pd.Timestamp(end)
    rows = [r for r in records if r.contract == header['contract'] and start <= r.timestamp < end
        and r.available_at <= end]
    expected = []
    t = start
    while t+pd.Timedelta(minutes=5) <= end:
        expected.append(t)
        t += pd.Timedelta(minutes=5)
    table = {r.timestamp: r for r in rows}
    if len(table) != len(rows):
        raise ValueError('duplicate_timestamp')
    if sorted(table) != expected or not expected:
        raise ValueError('incomplete_or_non_grid')
    ordered = [table[t] for t in expected]
    if any(r.available_at != r.timestamp+pd.Timedelta(minutes=5) for r in ordered):
        raise ValueError('availability_not_barend')
    for r in ordered:
        values = [r.open, r.high, r.low, r.close]
        if not all(math.isfinite(v) and v > 0 for v in values):
            raise ValueError('invalid_prices')
        if not r.low <= min(r.open, r.close) <= max(r.open, r.close) <= r.high:
            raise ValueError('incoherent_OHLC')
    return dict(open=float(ordered[0].open), close=float(ordered[-1].close),
        high=max(float(r.high) for r in ordered), low=min(float(r.low) for r in ordered),
        source_latest=max(r.available_at for r in ordered))


def independent_initial(header, records):
    cut = pd.Timestamp(header['cutoff'])
    a = header['atr']
    if a is None or not math.isfinite(a) or a <= 0:
        raise ValueError('Invalid initial ATR')
    block = exact_block(header, records, cut-pd.Timedelta(hours=1), cut)
    if block['close'] != header['anchor'] or block['high'] > header['observed'][0] or block['low'] < header['observed'][1]:
        raise ValueError('Initial publication identity mismatch')
    return dict(signature=INITIAL, C=(block['close']-block['open'])/a,
        U=(block['high']-block['open'])/a, D=(block['open']-block['low'])/a, **block)


def independent_future(header, calendar, records):
    initial = independent_initial(header, records)
    previous = initial['close']; a = header['atr']; result = []
    for spec in independent_blocks(header, calendar):
        block = exact_block(header, records, spec['start'], spec['end'])
        values = [(block['open']-previous)/a, (block['close']-block['open'])/a,
            (block['high']-block['open'])/a, (block['open']-block['low'])/a]
        if not all(math.isfinite(v) for v in values) or values[2] < 0 or values[3] < 0 or not -values[3] <= values[1] <= values[2]:
            raise ValueError('Invalid future geometry')
        result.append(dict(signature=spec['signature'], G=values[0], C=values[1], U=values[2], D=values[3],
            source_latest=block['source_latest']))
        previous = block['close']
    return result


def closed_rows_before_quality(rows, cutoff):
    """Read closed payload only after end guard and504-source truncation."""
    selected = sorted([r for r in rows if pd.Timestamp(r.header['end']) <= pd.Timestamp(cutoff)],
        key=lambda r: r.header['session'])[-504:]
    return [(r, r.closed_payload(cutoff)) for r in selected]


def independent_scaler(x):
    x = np.asarray(x, dtype=float)
    median = np.quantile(x, .5, axis=0)
    spread = np.quantile(x, .75, axis=0)-np.quantile(x, .25, axis=0)
    return median, np.where(spread > 1e-6, spread, 1.)


def independent_neighbor_ids(x, query, scale):
    x = np.asarray(x, dtype=float); query = np.asarray(query, dtype=float)
    with np.errstate(over='ignore', invalid='ignore'):
        d2 = ((x[:, 0]-query[0])/scale[0])**2+((x[:, 1]-query[1])/scale[1])**2
    if not np.isfinite(d2).all():
        raise FloatingPointError('Nonfinite KNN distance')
    n = len(x); nominal = max(60, math.ceil(n/4))
    if n < 60:
        raise ValueError('Fewer60 donor sessions')
    boundary = sorted(float(v) for v in d2)[nominal-1]
    ids = np.flatnonzero(d2 <= boundary)  # Canonical input order, not distance order.
    return ids, nominal, int(np.count_nonzero(d2 == boundary))


def independent_paths(header, initial, specs, library, kind, uniforms=None):
    """Scalar simulation oracle; no producer sampling/composition code reused."""
    if kind not in ['independent', 'markov']:
        raise ValueError('Invalid path kind')
    uniforms = np.random.RandomState(271828).random_sample((512, 18)) if uniforms is None else uniforms
    if len(specs) > 18:
        raise ValueError('Unsupported calendar')
    a = header['atr']; outcomes = []; choices = []; actual = []; nominal = []; ties = []
    for path in range(512):
        previous_close = float(header['anchor'])
        high, low = map(float, header['observed'])
        state = np.array([initial['C'], initial['U']+initial['D']])
        previous_signature = INITIAL
        row_choices = []
        for j, spec in enumerate(specs):
            data = library[(previous_signature, spec['signature'])]
            n = len(data['y'])
            if n < 60:
                raise ValueError('Fewer60 donor sessions')
            if kind == 'independent':
                ids = np.arange(n); k = n; boundary_ties = 0
            else:
                ids, k, boundary_ties = independent_neighbor_ids(data['x'], state, data['scale'])
            selected = int(ids[math.floor(float(uniforms[path, j])*len(ids))])
            g, c, u, d = map(float, data['y'][selected])
            opening = previous_close+a*g
            block_high, block_low, closing = opening+a*u, opening-a*d, opening+a*c
            if not all(math.isfinite(v) and v > 0 for v in [opening, block_high, block_low, closing]):
                raise FloatingPointError('Invalid simulated prices')
            if not block_low <= min(opening, closing) <= max(opening, closing) <= block_high:
                raise FloatingPointError('Incoherent simulated OHLC')
            high, low = max(high, block_high), min(low, block_low)
            previous_close = closing
            state = np.array([c, u+d])
            previous_signature = spec['signature']
            row_choices.append(selected)
            actual.append(len(ids)); nominal.append(k); ties.append(boundary_ties)
        outcomes.append([(high-header['observed'][0])/a, (header['observed'][1]-low)/a])
        choices.append(row_choices)
    y = np.asarray(outcomes)
    with np.errstate(over='raise', invalid='raise'):
        assert np.isfinite(y*y).all()
    return y, np.asarray(choices, dtype=np.int64), dict(actual=actual, nominal=nominal, boundary_ties=ties)


def reference_archive_row(original, calendar, records):
    header = {k: original.get(k) for k in ['session', 'mode', 'contract', 'cutoff', 'end', 'anchor', 'atr', 'observed', 'feature_source_latest']}
    assert pd.Timestamp(header['end']) == pd.Timestamp(calendar['end'])
    cut = pd.Timestamp(header['cutoff'])
    specs = independent_blocks(header, calendar)
    initial = dict(available=False, reason=None, signature=INITIAL, source_latest=None)
    try:
        block = exact_block(header, records, cut-pd.Timedelta(hours=1), cut)
    except ValueError as error:
        initial['reason'] = str(error)
    else:
        initial['source_latest'] = block['source_latest']
        atr = header.get('atr')
        if atr is None or not math.isfinite(atr) or atr <= 0:
            initial['reason'] = 'invalid_ATR'
        elif len([header.get('anchor'), *(header.get('observed') or [None, None])]) != 3 or not all(
            v is not None and math.isfinite(v) and v > 0
            for v in [header.get('anchor'), *(header.get('observed') or [None, None])]):
            initial['reason'] = 'invalid_prefix_snapshot'
        elif block['close'] != header['anchor']:
            initial['reason'] = 'anchor_mismatch'
        elif block['high'] > header['observed'][0] or block['low'] < header['observed'][1]:
            initial['reason'] = 'prefix_mismatch'
        else:
            with np.errstate(over='ignore', invalid='ignore', divide='ignore'):
                c = (block['close']-block['open'])/atr
                u = (block['high']-block['open'])/atr
                d = (block['open']-block['low'])/atr
                valid = np.isfinite([c, u, d, u+d]).all()
            if not valid:
                initial['reason'] = 'nonfinite_normalization'
            else:
                initial.update(available=True, C=c, U=u, D=d, close=block['close'], high=block['high'], low=block['low'])
    future = dict(available_at=header['end'], training_valid=bool(original.get('training_valid', False)),
        complete=False, reason=None, blocks=[])
    if not initial['available']:
        future['reason'] = 'initial_invalid'
    elif not future['training_valid']:
        future['reason'] = 'training_invalid'
    else:
        previous = initial['close']; atr = header['atr']
        for spec in specs:
            try:
                block = exact_block(header, records, spec['start'], spec['end'])
            except ValueError as error:
                future['reason'] = str(error)
                break
            with np.errstate(over='ignore', invalid='ignore', divide='ignore'):
                g, c, u, d = ((block['open']-previous)/atr, (block['close']-block['open'])/atr,
                    (block['high']-block['open'])/atr, (block['open']-block['low'])/atr)
                valid = np.isfinite([g, c, u, d, u+d]).all()
            if not valid:
                future['reason'] = 'nonfinite_normalization'
                break
            future['blocks'].append(dict(signature=spec['signature'], G=g, C=c, U=u, D=d, source_latest=block['source_latest']))
            previous = block['close']
        else:
            future['complete'] = True
    return dict(header=header, known_initial=initial, calendar=dict(future_blocks=specs), private_future=future)


def compare_nested(actual, expected, path=''):
    if isinstance(expected, dict):
        assert set(actual) == set(expected), (path, 'keys')
        for key, value in expected.items():
            compare_nested(actual[key], value, path+'/'+key)
    elif isinstance(expected, list):
        assert len(actual) == len(expected), (path, 'length')
        for i, value in enumerate(expected):
            compare_nested(actual[i], value, path+f'/{i}')
    elif isinstance(expected, pd.Timestamp):
        assert pd.Timestamp(actual) == expected, path
    else:
        assert actual == expected, (path, actual, expected)


def verify_archive_lineage(cfg):
    """Source preflight only; no fitting or predictive metrics."""
    import pyarrow.parquet as pq
    from collections import Counter
    from src.data.cme_calendar import build_calendar, calendar_rows_for_csv
    assert sha(cfg['archive']) == cfg['path_archive_sha256']
    assert sha(cfg['archive_manifest']) == cfg['path_archive_manifest_sha256']
    manifest = read(cfg['archive_manifest'])
    assert manifest['output'] == cfg['archive'] and manifest['output_sha256'] == cfg['path_archive_sha256']
    assert manifest['rows'] == 2065 and manifest['holdout_price_rows_read'] == 0
    assert manifest['calendar_certification_changed'] is False and manifest['public_raw_prices'] is False
    for name, key in [('input', 'input_sha256'), ('parent_feature_manifest', 'parent_manifest_sha256'),
        ('bar_cache', 'bar_cache_sha256'), ('calendar', 'calendar_sha256'), ('protocol', 'protocol_sha256')]:
        assert sha(manifest[name]) == manifest[key]
    for name, digest in manifest['code_files_sha256'].items():
        assert sha(name) == digest
    archive = read(cfg['archive'])
    assert archive['version'] == manifest['version'] == 'path_transition_v49'
    for key in ['input_sha256', 'bar_cache_sha256', 'calendar_sha256']:
        assert archive[key] == manifest[key]
    rows = archive['rows']; assert len(rows) == 2065
    originals = [r for r in read(manifest['input']) if r['mode'] == 'midnight']
    assert len(originals) == 2065 and len({r['header']['session'] for r in rows}) == 2065
    file = pq.ParquetFile(ROOT/manifest['bar_cache'])
    index = file.schema_arrow.names.index('timestamp')
    for i in range(file.num_row_groups):
        stats = file.metadata.row_group(i).column(index).statistics
        assert stats is not None and stats.has_min_max
        assert pd.Timestamp(stats.max) < pd.Timestamp('2025-01-01T00:00Z')
    assert file.metadata.num_rows == manifest['source_rows']
    assert manifest['decoded_columns'] == ['timestamp', 'available_at', 'contract', 'open', 'high', 'low', 'close']
    calendar = build_calendar()
    pd.testing.assert_frame_equal(calendar_rows_for_csv(calendar).reset_index(drop=True),
        pd.read_csv(ROOT/manifest['calendar']).reset_index(drop=True), check_dtype=False)
    lookup = {r['session']: r for r in calendar.to_dict('records') if r['is_open']}
    bars = file.read(columns=manifest['decoded_columns']).to_pandas()
    wall = bars.timestamp.dt.tz_convert('America/New_York').dt.tz_localize(None)
    bars['_session'] = (wall+pd.Timedelta(hours=6)).dt.strftime('%Y-%m-%d')
    groups = {s: list(g.drop(columns='_session').itertuples(index=False)) for s, g in bars.groupby('_session')}
    for original, row in zip(originals, rows):
        header = row['header']
        assert header['session'] == original['session'] < '2025-01-01'
        # After-close lineage audit: establish end fence before private future.
        assert pd.Timestamp(header['end']) < pd.Timestamp('2025-01-01T00:00Z')
        expected = reference_archive_row(original, lookup[header['session']], groups.get(header['session'], []))
        compare_nested(row, expected, header['session'])
    initial_counts = dict(Counter(r['known_initial']['reason'] or 'available' for r in rows))
    future_counts = dict(Counter(r['private_future']['reason'] or 'complete' for r in rows))
    signatures = dict(Counter(b['signature'] for r in rows for b in r['calendar']['future_blocks']))
    assert initial_counts == manifest['initial_reason_counts'] and future_counts == manifest['future_reason_counts']
    assert signatures == manifest['signature_counts']
    assert sum(r['known_initial']['available'] for r in rows) == manifest['initial_available']
    assert sum(r['private_future']['complete'] for r in rows) == manifest['complete_closed_sources']
    result = dict(rows_reconstructed=2065, initial_reason_counts=initial_counts, future_reason_counts=future_counts,
        initial_available=manifest['initial_available'], complete_closed_sources=manifest['complete_closed_sources'],
        exact_source_grid_and_block_ohlc=True, independently_reconstructed_G_C_U_D=True,
        source_footer_fences_before_price_decoding=True, holdout_price_rows_read=0,
        disclosure='Calendar source and Arrow I/O shared; block segmentation, exact timestamp dictionaries, OHLC extrema, initial identities and paired normalized quadruples reconstructed independently; after-close lineage audit is not current-query gating')
    (ROOT/'results/PATH_TRANSITION_V49_ARCHIVE_VERIFICATION.json').write_text(json.dumps(result, indent=2)+'\n')
    return manifest, rows


def guarded_future(row, cutoff):
    if pd.Timestamp(row['header']['end']) > pd.Timestamp(cutoff):
        raise ValueError('Unclosed path payload')
    payload = row['private_future']
    assert pd.Timestamp(payload['available_at']) == pd.Timestamp(row['header']['end'])
    return payload


def template_valid(row):
    h = row['header']; cut, end = pd.Timestamp(h['cutoff']), pd.Timestamp(h['end'])
    specs = row['calendar']['future_blocks']
    if not 1 <= len(specs) <= 18 or row['known_initial']['signature'] != INITIAL:
        return False
    previous = cut
    for i, spec in enumerate(specs):
        start, stop = pd.Timestamp(spec['start']), pd.Timestamp(spec['end'])
        if start.tzinfo is None or stop.tzinfo is None or start < previous or stop <= start or stop > end:
            return False
        if i == 0 and start != cut:
            return False
        duration = (stop-start).total_seconds()/60
        gap = (start-previous).total_seconds()/60
        if start.value % pd.Timedelta(minutes=5).value or stop.value % pd.Timedelta(minutes=5).value:
            return False
        if duration > 60 or stop > start.floor('h')+pd.Timedelta(hours=1):
            return False
        signature = f'{start.tz_convert("America/New_York").strftime("%H:%M")}_{int(duration)}m_gap{int(gap)}m'
        if duration % 5 or gap % 5 or spec['signature'] != signature:
            return False
        previous = stop
    return previous == end


def initial_is_valid(row):
    h, p = row['header'], row['known_initial']
    if p.get('source_latest') is not None and pd.Timestamp(p['source_latest']) > pd.Timestamp(h['cutoff']):
        raise ValueError('Future initial source')
    if not p.get('available'):
        return False
    a = h.get('atr')
    values = [p.get(k) for k in ['C', 'U', 'D', 'close', 'high', 'low']]
    if a is None or not math.isfinite(a) or a <= 0 or any(v is None or not math.isfinite(v) for v in values):
        return False
    c, u, d, close, high, low = values
    return bool(math.isfinite(u+d) and u >= 0 and d >= 0 and -d <= c <= u and close == h['anchor']
        and low > 0 and h['observed'][1] <= low <= close <= high <= h['observed'][0])


def independent_library(rows, cutoff):
    from collections import Counter
    selected = sorted((r for r in rows if pd.Timestamp(r['header']['end']) <= pd.Timestamp(cutoff)),
        key=lambda r: r['header']['session'])[-504:]
    transitions = {}; donors = []; rejected = Counter()
    for row in selected:
        payload = guarded_future(row, cutoff)
        if not payload.get('training_valid') or not payload.get('complete') or not initial_is_valid(row):
            rejected[payload.get('reason') or 'invalid_closed_source'] += 1
            continue
        if not template_valid(row):
            rejected['invalid_closed_template'] += 1
            continue
        blocks, specs = payload['blocks'], row['calendar']['future_blocks']
        assert len(blocks) == len(specs) and all(b['signature'] == s['signature'] for b, s in zip(blocks, specs))
        quads = np.asarray([[b[k] for k in ['G', 'C', 'U', 'D']] for b in blocks], float)
        if not np.isfinite(quads).all() or (quads[:, 2:] < 0).any() or (quads[:, 1] < -quads[:, 3]).any() or (quads[:, 1] > quads[:, 2]).any():
            rejected['invalid_closed_quadruples'] += 1
            continue
        for block, spec in zip(blocks, specs):
            assert pd.Timestamp(block['source_latest']) <= pd.Timestamp(spec['end'])
        with np.errstate(over='ignore', invalid='ignore'):
            ranges = quads[:, 2]+quads[:, 3]
        if not np.isfinite(ranges).all():
            rejected['nonfinite_closed_state'] += 1
            continue
        sid = row['header']['session']; donors.append(sid)
        p = row['known_initial']; previous_state = [p['C'], p['U']+p['D']]
        previous_signature = INITIAL
        for block, quad in zip(blocks, quads):
            key = previous_signature+' -> '+block['signature']
            data = transitions.setdefault(key, dict(ids=[], x=[], y=[]))
            data['ids'].append(sid); data['x'].append(previous_state); data['y'].append(quad)
            previous_state = [quad[1], quad[2]+quad[3]]
            previous_signature = block['signature']
    numerical_error = None
    for data in transitions.values():
        data['x'], data['y'] = np.asarray(data['x']), np.asarray(data['y'])
        with np.errstate(over='ignore', invalid='ignore'):
            spread = np.quantile(data['x'], .75, axis=0)-np.quantile(data['x'], .25, axis=0)
            _, data['scale'] = independent_scaler(data['x'])
        if not np.isfinite(spread).all():
            numerical_error = 'nonfinite_transition_scaler'
    return dict(fit_cutoff=pd.Timestamp(cutoff), latest_end=max((pd.Timestamp(r['header']['end']) for r in selected), default=None),
        source_window_ids=[r['header']['session'] for r in selected], donor_ids=donors,
        rejected=dict(rejected), transitions=transitions, numerical_error=numerical_error)


def batched_independent_paths(header, initial, specs, library, kind):
    """Same oracle with column-major sorted distances; no partition/cumsum sampler."""
    uniforms = np.random.RandomState(271828).random_sample((512, 18))
    a = float(header['atr']); close = np.full(512, float(header['anchor']))
    high, low = np.full(512, float(header['observed'][0])), np.full(512, float(header['observed'][1]))
    state_c = np.full(512, initial['C']); state_r = np.full(512, initial['U']+initial['D'])
    previous = INITIAL; choices = []; details = {}
    with np.errstate(over='raise', invalid='raise', divide='raise'):
        for slot, spec in enumerate(specs):
            data = library[(previous, spec['signature'])]; n = len(data['y'])
            nominal = max(60, math.ceil(n/4))
            if n < 60:
                raise ValueError('insufficient_transition_support')
            if kind == 'independent':
                actual = np.full(512, n)
                ids = np.floor(uniforms[:, slot]*n).astype(np.int64)
            else:
                dc = (data['x'][:, 0, None]-state_c[None, :])/data['scale'][0]
                dr = (data['x'][:, 1, None]-state_r[None, :])/data['scale'][1]
                d2 = dc*dc+dr*dr
                if not np.isfinite(d2).all():
                    raise FloatingPointError('Nonfinite squared distances')
                thresholds = np.sort(d2, axis=0)[nominal-1]
                allowed = d2 <= thresholds[None, :]
                actual = allowed.sum(axis=0)
                ids = np.array([np.flatnonzero(allowed[:, path])[math.floor(uniforms[path, slot]*actual[path])]
                    for path in range(512)], dtype=np.int64)
            g, c, u, d = data['y'][ids].T
            opening = close+a*g; bh = opening+a*u; bl = opening-a*d; close = opening+a*c
            if not np.isfinite(np.column_stack([opening, bh, bl, close])).all() or np.min(np.column_stack([opening, bh, bl, close])) <= 0:
                raise FloatingPointError('Invalid simulated price')
            if (bh < np.maximum(opening, close)).any() or (bl > np.minimum(opening, close)).any():
                raise FloatingPointError('Incoherent simulated OHLC')
            high = np.maximum(high, bh); low = np.minimum(low, bl)
            state_c, state_r = c, u+d
            previous = spec['signature']; choices.append(ids)
            keys, counts = np.unique(actual, return_counts=True)
            details[slot] = dict(N=n, K_nominal=nominal, K_actual_min=int(actual.min()),
                K_actual_max=int(actual.max()), K_actual_mean=float(actual.mean()),
                K_actual_histogram={int(k): int(v) for k, v in zip(keys, counts)},
                boundary_tie_expansion_paths=int((actual > nominal).sum()) if kind == 'markov' else 0)
        y = np.column_stack([(high-header['observed'][0])/a, (header['observed'][1]-low)/a])
        assert np.isfinite(y*y).all() and np.isfinite((y*a)**2).all()
        assert np.isfinite(np.column_stack([high, low])*4).all()
    return y, np.column_stack(choices), details


def json_digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def normalized_library(own, specs):
    result = {}; previous = INITIAL
    for spec in specs:
        result[(previous, spec['signature'])] = own['transitions'][previous+' -> '+spec['signature']]
        previous = spec['signature']
    return result


def prove_numeric_fallback(reason, query, initial, specs, own, kind, wm):
    """A producer reason alone is insufficient evidence of numeric failure."""
    if reason == 'numerical_simulation' and own['numerical_error'] is not None:
        return
    try:
        scenarios, _, _ = batched_independent_paths(query, initial, specs, normalized_library(own, specs), kind)
    except (FloatingPointError, OverflowError):
        assert reason == 'numerical_simulation', 'Renderer fallback occurred before valid scenarios'
        return
    assert reason == 'numerical_renderer', 'Unexplained simulation fallback: independent simulation succeeded'
    from scripts.audit_kernel_mixture_v41 import manual_bandwidth, manual_candidates, manual_scores
    try:
        with np.errstate(over='raise', invalid='raise', divide='raise'):
            weights = np.full(512, 1/512)
            bandwidth = manual_bandwidth(scenarios, weights, query['atr'])
            high, low = manual_candidates(scenarios, weights, query, wm)
            scores = manual_scores(scenarios, weights, bandwidth, query, wm, high, low)
            if not all(np.isfinite(v).all() for v in [bandwidth, high, low, scores]):
                raise FloatingPointError('Nonfinite independent rendering')
    except (FloatingPointError, OverflowError):
        return
    raise AssertionError('Unexplained renderer fallback: independent rendering succeeded')


def main():
    from threadpoolctl import threadpool_limits
    from experiments.run_extensions_v7 import publication_query
    from src.models.path_transition_v49 import PathTransitionRectangle
    from scripts.audit_kernel_mixture_v41 import manual_bandwidth, manual_candidates, manual_scores
    cfg = read('configs/midnight_path_transition_v49.json')
    run = read(f'results/{EXP}.json')
    assert cfg == run['config']
    assert sha('src/models/path_transition_v49.py') == cfg['path_transition_model_sha256']
    assert sha(cfg['archive']) == cfg['path_archive_sha256']
    assert sha(cfg['archive_manifest']) == cfg['path_archive_manifest_sha256']
    rows = read(cfg['archive'])['rows']
    data = [r for r in read(cfg['feature_input']) if r['mode'] == 'midnight']
    for r in data:
        assert r['session'] < '2025-01-01'
        for key in ['cutoff', 'end', 'feature_source_latest']:
            if r.get(key) is not None:
                r[key] = pd.Timestamp(r[key])
    groups = read(cfg['feature_groups_file'])
    columns = [c for g in cfg['feature_sets']['fixed_path_context'] for c in groups[g]]
    journals = {kind: {wm: {r['session']: r for r in read(
        f'data/processed/{EXP}_midnight_path_{kind}__fixed_path_context_{wm}_journal.json')}
        for wm in ['W1', 'W2']} for kind in ['baseline', 'independent', 'markov']}
    original = {wm: {r['session']: r for r in read(
        f'data/processed/EXP-20261125-022_midnight_smooth_scott__deviations_{wm}_journal.json')}
        for wm in ['W1', 'W2']}
    baseline_rows = 0
    fields = ['hod_zone', 'lod_zone', 'width_cap', 'state_probabilities', 'predictive_rectangle_mass']
    for wm in ['W1', 'W2']:
        assert set(journals['baseline'][wm]) == set(original[wm])
        for sid, stored in journals['baseline'][wm].items():
            for key in fields:
                assert np.array_equal(stored.get(key), original[wm][sid].get(key)), ('022 control', wm, sid, key)
            baseline_rows += 1
    libraries = {}; support_digests = {}; total = active = fallback = 0
    max_mass_error = 0.; scenario_batches = donor_choices = 0
    with threadpool_limits(limits=1):
        for kind in ['independent', 'markov']:
            model = PathTransitionRectangle(columns, kind)
            batch_key = None; batch = None
            for i, current in enumerate(data):
                if not cfg['evaluation_start'] <= current['session'] <= cfg['evaluation_end']:
                    continue
                history = [r for r in data[:i] if r['end'] <= current['cutoff'] and r['training_valid']][-504:]
                if not current['valid'] or len(history) < 60:
                    continue
                query = publication_query(current)
                for wm in ['W1', 'W2']:
                    prediction = model.forecast(history, query, wm)
                    stored = journals[kind][wm][current['session']]
                    for key in fields:
                        assert np.array_equal(prediction.get(key), stored.get(key)), (kind, wm, current['session'], key)
                    # Genuine baseline is evaluated by the producer at every query,
                    # so both source control and fallback cadence can be checked.
                    baseline = model.baseline.forecast(history, query, wm)
                    for key in fields:
                        assert np.array_equal(baseline.get(key), original[wm][current['session']].get(key))
                    archive_row = model.by_session[current['session']]
                    lib = model.library
                    marker = lib['fit_cutoff'].isoformat()
                    if marker not in libraries:
                        libraries[marker] = independent_library(rows, lib['fit_cutoff'])
                    own = libraries[marker]
                    for key in ['source_window_ids', 'donor_ids', 'rejected', 'fit_cutoff', 'latest_end', 'numerical_error']:
                        assert own[key] == lib[key], (kind, marker, key)
                    assert set(own['transitions']) == set(lib['transitions'])
                    for key, entry in own['transitions'].items():
                        actual_entry = lib['transitions'][key]
                        assert entry['ids'] == actual_entry['ids']
                        assert np.array_equal(entry['x'], actual_entry['x'])
                        assert np.array_equal(entry['y'], actual_entry['quadruples'])
                        assert np.array_equal(entry['scale'], actual_entry['scale'])
                    support_digests[marker] = json_digest(own['source_window_ids'])
                    assert stored['path_source_window_sha256'] == support_digests[marker]
                    assert stored['path_donor_sessions_sha256'] == json_digest(own['donor_ids'])
                    assert pd.Timestamp(stored['path_fit_cutoff']) == own['fit_cutoff'] <= current['cutoff']
                    assert pd.Timestamp(stored['path_training_latest_end']) == own['latest_end'] <= own['fit_cutoff']
                    initial = archive_row['known_initial']; specs = archive_row['calendar']['future_blocks']
                    assert initial_is_valid(archive_row) == bool(initial.get('available'))
                    if not initial_is_valid(archive_row):
                        expected_reason = 'initial_invalid'
                    elif not template_valid(archive_row):
                        expected_reason = 'unsupported_calendar'
                    elif own['numerical_error'] is not None:
                        expected_reason = 'numerical_simulation'
                    elif any(key not in own['transitions'] or len(own['transitions'][key]['ids']) < 60
                        for key in [previous+' -> '+block['signature'] for previous, block in zip(
                            [INITIAL]+[s['signature'] for s in specs[:-1]], specs)]):
                        expected_reason = 'insufficient_transition_support'
                    else:
                        expected_reason = None
                    if stored['path_fallback_reason'] is not None:
                        reason = stored['path_fallback_reason']
                        if reason != expected_reason:
                            assert expected_reason is None and reason in ['numerical_simulation', 'numerical_renderer']
                        if reason in ['numerical_simulation', 'numerical_renderer']:
                            prove_numeric_fallback(reason, query, initial, specs, own, kind, wm)
                        for key in fields:
                            assert np.array_equal(stored.get(key), original[wm][current['session']].get(key))
                        assert stored['path_simulated_paths'] == 0
                        fallback += 1; total += 1
                        continue
                    assert expected_reason is None
                    if batch_key != current['session']:
                        batch = batched_independent_paths(query, initial, specs, normalized_library(own, specs), kind)
                        batch_key = current['session']; scenario_batches += 1
                    scenarios, choices, details = batch
                    payload = model.renderer.model.payload
                    assert scenarios.tobytes() == np.ascontiguousarray(payload[0]).tobytes(), (kind, current['session'], 'scenario bytes')
                    assert hashlib.sha256(np.ascontiguousarray(choices.astype('<i8')).tobytes()).hexdigest() == stored['path_choices_sha256']
                    assert hashlib.sha256(np.ascontiguousarray(scenarios).tobytes()).hexdigest() == stored['path_scenarios_sha256']
                    uniforms = np.random.RandomState(271828).random_sample((512, 18))
                    assert hashlib.sha256(uniforms.tobytes()).hexdigest() == stored['path_uniforms_sha256']
                    previous = INITIAL
                    for slot, spec in enumerate(specs):
                        key = previous+' -> '+spec['signature']; actual_d = stored['path_transition_diagnostics'][key]
                        for field, value in details[slot].items():
                            actual_value = actual_d[field]
                            if field == 'K_actual_histogram':
                                actual_value = {int(k): v for k, v in actual_value.items()}
                            assert actual_value == value, (kind, key, field)
                        assert actual_d['donor_sessions_sha256'] == json_digest(own['transitions'][key]['ids'])
                        previous = spec['signature']
                    assert stored['path_simulated_paths'] == 512
                    assert stored['path_is_observed_market_data'] is False and stored['path_mass_is_calibrated'] is False
                    weights = np.full(512, 1/512)
                    assert np.array_equal(weights, payload[1])
                    states = (scenarios[:, 0] > 1e-9).astype(int)+2*(scenarios[:, 1] > 1e-9).astype(int)
                    masses = np.array([np.count_nonzero(states == s)/512 for s in range(4)])
                    assert np.array_equal(masses, payload[2])
                    bandwidth = manual_bandwidth(scenarios, weights, current['atr'])
                    assert np.allclose(bandwidth, stored['kernel_bandwidth_atr'], rtol=0, atol=1e-12)
                    high, low = manual_candidates(scenarios, weights, query, wm)
                    scores = manual_scores(scenarios, weights, bandwidth, query, wm, high, low)
                    u, v = np.unravel_index(np.argmax(scores), scores.shape)
                    assert stored['hod_zone'][0] == float(high[u]) and stored['lod_zone'][1] == float(low[v])
                    error = abs(float(scores[u, v])-stored['predictive_rectangle_mass'])
                    max_mass_error = max(max_mass_error, error)
                    assert error < 1e-12
                    donor_choices += choices.size; active += 1; total += 1
            print('path transition replay', kind, total, flush=True)
    assert total == 6180 and baseline_rows == 3102
    result = dict(experiment_id=EXP, baseline022_exact_rows=baseline_rows, new_outputs_recomputed=total,
        active_outputs=active, fallback_outputs=fallback, independent_scenario_batches=scenario_batches,
        donor_choices_reconstructed=donor_choices, monthly_closed_libraries=len(libraries),
        max_rectangle_mass_error=max_mass_error, closed_future_guard_before_access=True,
        exact_tie_sorted_threshold_and_canonical_ids=True, holdout_price_rows_read=0,
        disclosure='Calendar source, baseline forest and Scott replay shared; source OHLC/G-C-U-D, closed-before-quality windows, transition matrices/scalers, sorted-distance tie sets, flatnonzero sampling, paths and CDF checks independently reconstructed')
    (ROOT/f'results/{EXP}_PATH_VERIFICATION.json').write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
