"""Causal prefix-only leg projection, one fixed coefficient, no outcome inputs."""
from itertools import combinations
import math
import numpy as np


def tick(x):
    # Beyond exact tick precision, avoid overflow before the common-validity check.
    return float(x) if abs(float(x)) >= 2**50 else math.floor(float(x) * 4 + .5) / 4


def project(a, b):
    return b - 3.5 * (a - b)


def legs_from_prefix(rows, publication):
    # rows: t,contract,O,H,L,C,V,available_at; missing active slots carry NaNs.
    buffer = []; legs = []; pending = None; last = None
    for row in rows:
        t = float(row[0])
        if t >= publication:
            continue  # no field of a future/unavailable bar enters the detector
        valid = (np.isfinite(row).all() and t + 300 <= row[7] <= publication and
                 row[3] >= max(row[2], row[5]) and row[4] <= min(row[2], row[5]))
        if not valid or (last is not None and (t != last[0] + 300 or row[1] != last[1])):
            buffer = []; legs = []; pending = None
        if not valid:
            last = None
            continue
        last = (t, row[1]); buffer.append(row)
        buffer = buffer[-5:]
        if len(buffer) < 5:
            continue
        z = np.array(buffer); center = z[2]
        high = bool(np.all(center[3] > z[[0, 1, 3, 4], 3]))
        low = bool(np.all(center[4] < z[[0, 1, 3, 4], 4]))
        if high == low:
            continue
        p = dict(kind='H' if high else 'L', t=float(center[0]),
                 price=float(center[3] if high else center[4]),
                 confirmed=float(z[:, 7].max()), contract=int(center[1]))
        if pending is not None and pending['kind'] != p['kind']:
            value=project(pending['price'], p['price'])
            legs.append(dict(id=f"{int(pending['t'])}/{int(p['t'])}", a=pending, b=p,
                             available_at=p['confirmed'], value=tick(value) if np.isfinite(value) else value))
            legs = legs[-3:]
        pending = p
    return legs


def clusters(values, legs):
    groups = []
    for n in range(2, len(values) + 1):
        for ids in combinations(range(len(values)), n):
            vv = [values[i] for i in ids]
            if max(vv) - min(vv) <= 40 + 1e-8:
                center = tick((min(vv) + max(vv)) / 2)
                if all(abs(v - center) <= 20 + 1e-8 for v in vv):
                    groups.append((set(ids), dict(center=center, count=n, span=max(vv)-min(vv),
                                  oldest_confirmation=min(legs[i]['available_at'] for i in ids),
                                  ids=sorted(legs[i]['id'] for i in ids))))
    maximal = [r for ids, r in groups if not any(ids < other for other, _ in groups)]
    # Keep highest-ranked provenance for a duplicate center.
    unique = {}
    for r in sorted(maximal, key=rank):
        unique.setdefault(r['center'], r)
    return list(unique.values())


def rank(c):
    return (-c['count'], c['span'], -c['oldest_confirmation'], c['center'], c['ids'])


def choose(catalogue, past, baseline):
    levels = None if baseline is None else list(baseline)
    selected = [None, None]
    if levels is None or past is None:
        return levels, selected, 'missing_baseline_or_prefix'
    for side in range(2):
        admissible = [c for c in catalogue if c['center'] >= past[0] - 1e-8] if side == 0 else [c for c in catalogue if c['center'] <= past[1] + 1e-8]
        if admissible:
            selected[side] = min(admissible, key=rank)
            levels[side] = selected[side]['center']
    if levels[0] < levels[1]:
        return list(baseline), [None, None], 'crossed_pair_common_baseline'
    return levels, selected, 'valid'


def decide(legs, scale, past, baseline, ordinal):
    base = None if baseline is None else list(baseline)
    result = {m:dict(levels=base, selected=[None,None], clusters=[], reason='invalid_scale_or_catalogue_common') for m in ['projection','placebo']}
    if scale is None or not np.isfinite(scale) or scale <= 0:
        return result
    values = [l['value'] for l in legs]
    if any(not np.isfinite(v) or v <= 0 for v in values):
        return result
    raw_shifted = [v + (1 if ordinal % 2 == 0 else -1)*scale/2 for v in values]
    if any(not np.isfinite(v) or v <= 0 for v in raw_shifted):
        return result
    shifted = [tick(v) for v in raw_shifted]
    if any(not np.isfinite(v) or v <= 0 for v in values + shifted):
        return result
    for method, vv in [('projection', values), ('placebo', shifted)]:
        cat = clusters(vv, legs)
        levels, selected, reason = choose(cat, past, base)
        result[method] = dict(levels=levels, selected=selected, clusters=cat, reason=reason)
    return result
