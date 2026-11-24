import numpy as np


def distance(value, interval):
    return max(interval[0] - value, value - interval[1], 0.)


def block_ci(values, block=10, repetitions=2000, seed=271828):
    x = np.asarray(values, dtype=float)
    if len(x) < 2 * block:
        return None  # no spurious precision on tiny samples
    rng = np.random.default_rng(seed)
    means = []
    # Same draws and circular blocks as the scalar implementation, batched to
    # avoid thousands of Python concatenations for every model and metric.
    for offset in range(0,repetitions,200):
        count=min(200,repetitions-offset)
        starts = rng.integers(0,len(x),size=(count,int(np.ceil(len(x)/block))))
        idx=((starts[:,:,None]+np.arange(block))%len(x)).reshape(count,-1)[:,:len(x)]
        means.extend(x[idx].mean(axis=1))
    return [float(v) for v in np.quantile(means, [.025, .975])]


def evaluate(rows):
    """Rows include every eligible session; absent forecast is a failure."""
    n = len(rows)
    if not n:
        return {"sessions": 0, "hod_accuracy": None, "lod_accuracy": None, "joint_accuracy": None}
    h, l, widths, errors, normalized_price, normalized_atr = [], [], [], [], [], []
    valid = 0
    unscorable = 0
    for r in rows:
        ok = r.get("hod_zone") is not None and r.get("lod_zone") is not None
        truth = r.get("hod") is not None and r.get("lod") is not None
        if ok:
            valid += 1
            ws = [r[k][1] - r[k][0] for k in ("hod_zone", "lod_zone")]
            widths += ws
            if r.get("anchor"):
                normalized_price += [w / r["anchor"] for w in ws]
            if r.get("atr"):
                normalized_atr += [w / r["atr"] for w in ws]
        if not truth:
            unscorable += 1
        if not ok or not truth:
            h.append(False); l.append(False)
            continue
        hd, ld = distance(r["hod"], r["hod_zone"]), distance(r["lod"], r["lod_zone"])
        h.append(hd == 0); l.append(ld == 0)
        errors += [hd, ld]
    h, l = np.array(h), np.array(l)
    joint = h & l
    missed = [v for v in errors if v > 0]
    return dict(sessions=n, valid_predictions=valid, missing_predictions=n-valid, unscorable_targets=unscorable,
                hod_accuracy=float(h.mean()), lod_accuracy=float(l.mean()), joint_accuracy=float(joint.mean()),
                fully_successful=int(joint.sum()), partially_successful=int((h ^ l).sum()),
                fully_failed=int((~h & ~l).sum()),
                mean_width=float(np.mean(widths)) if widths else None,
                median_width=float(np.median(widths)) if widths else None,
                max_width=max(widths) if widths else None,
                mean_width_by_price=float(np.mean(normalized_price)) if normalized_price else None,
                mean_width_by_atr=float(np.mean(normalized_atr)) if normalized_atr else None,
                mean_miss_distance=float(np.mean(missed)) if missed else None,
                median_error=float(np.median(errors)) if errors else None,
                error_percentiles=[float(x) for x in np.quantile(errors,[.5,.9,.95,.99])] if errors else None,
                hod_ci95=block_ci(h), lod_ci95=block_ci(l), joint_ci95=block_ci(joint))
