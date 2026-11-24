import numpy as np
import pandas as pd
from src.features.volatility import atr
from src.models.baselines import predict
from src.prediction.zones import width


def build_examples(daily, bars, mode):
    """Opening tick unavailable in OHLC exports: use last completed close.

    This is an explicit reference-price baseline, not an exact opening-tick model.
    """
    examples = []
    for row in daily.itertuples():
        cutoff = row.start if mode == "globex_open" else pd.Timestamp(f"{row.session} 00:00", tz="America/New_York").tz_convert("UTC")
        past = daily[daily.end <= cutoff].copy()
        # A contract change resets warmup instead of injecting a raw roll gap.
        if len(past):
            changes = (past.contract.ne(past.contract.shift()) | ~past.complete | ~past.complete.shift(1, fill_value=False)).cumsum()
            past = past[changes == changes.iloc[-1]]
            past = past[past.complete]
        scale = float(atr(past).iloc[-1]) if len(past) >= 14 else np.nan
        available = bars[(bars.available_at <= cutoff) & (bars.contract == row.contract)]
        anchor = float(available.close.iloc[-1]) if len(available) else np.nan
        fresh = len(available) and cutoff - available.available_at.iloc[-1] <= pd.Timedelta(hours=74 if mode == "globex_open" else 1)
        obs = bars[(bars.session == row.session) & (bars.available_at <= cutoff)]
        future = bars[(bars.session == row.session) & (bars.timestamp >= cutoff)]
        examples.append(dict(session=row.session, cutoff=cutoff, end=row.end, contract=row.contract,
                             anchor=anchor, atr=scale, valid=bool(row.complete and fresh and np.isfinite(scale) and scale > 0 and np.isfinite(anchor)),
                             hod=float(row.high) if np.isfinite(row.high) else None,
                             lod=float(row.low) if np.isfinite(row.low) else None,
                             observed=(float(obs.high.max()), float(obs.low.min())) if len(obs) else None,
                             future_hod=float(future.high.max()) if len(future) else None,
                             future_lod=float(future.low.min()) if len(future) else None))
    return examples


def walk_forward(examples, kind, width_model="W1", reference_atr=None, min_train=60, train_window=None, evaluation_start=None):
    """All sessions after fixed evaluation start count; invalid rows are failures.

    No automatic final-test release, no hyperparameter search on test.
    """
    if evaluation_start is None:
        raise ValueError("Pre-register an evaluation start")
    results = []
    for i, e in enumerate(examples):
        if e["session"] < evaluation_start:
            continue
        eligible = [p for p in examples[:i] if p.get("training_valid", p["valid"]) and p["end"] <= e["cutoff"]]
        if train_window:
            eligible = eligible[-train_window:]
        row = {**e, "hod_zone": None, "lod_zone": None, "reason": None}
        if not e["valid"]:
            row["reason"] = e.get("input_reason") or "invalid_input_or_incomplete_session"
        elif len(eligible) < min_train:
            row["reason"] = "insufficient_training_history"
        else:
            if kind=='conditional_joint_mass':
                def conditioning(p):
                    f=[np.log(p['atr']/p['anchor'])]
                    if p['observed'] is not None:
                        f.extend([(p['observed'][0]-p['anchor'])/p['atr'],(p['observed'][1]-p['anchor'])/p['atr']])
                    return f
                f=np.asarray([conditioning(p) for p in eligible])
                q=np.asarray(conditioning(e))
                spread=np.quantile(f,.75,axis=0)-np.quantile(f,.25,axis=0)
                spread=np.maximum(spread,1e-6)
                distances=np.sum(((f-q)/spread)**2,axis=1)
                neighbors=max(min_train,int(np.ceil(len(eligible)/4)))
                order=np.argsort(distances,kind='stable')[:neighbors]
                eligible=[eligible[j] for j in order]
            row['training_samples']=len(eligible)
            row['training_latest_end']=max(p['end'] for p in eligible)
            history = np.array([[(p["hod"] - p["anchor"]) / p["atr"], (p["lod"] - p["anchor"]) / p["atr"]] for p in eligible])
            try:
                cap = width(width_model, e["anchor"], e["atr"], reference_atr)
                row["hod_zone"], row["lod_zone"] = predict(history, e["anchor"], e["atr"], cap, kind, e["observed"])
                row["width_cap"] = cap
            except ValueError as error:
                row["reason"] = str(error)
        if e["observed"] and e["hod"] is not None:
            row["hod_already_formed"] = e["observed"][0] == e["hod"]
            row["lod_already_formed"] = e["observed"][1] == e["lod"]
        results.append(row)
    return results
