"""Only closed historical days may be labelled. Strict future first-policy return."""
from copy import deepcopy
from .nq_i06_policy import query


PREDICTIVE=['side','emitted_at','center','current_close','event','features','feature_reason','last_observed_extreme_available_at']
META=['base_cutoff','base_latest_end','calibration_cutoff','calibration_latest_end']


def prediction_day(original,previous=None):
    # target/first are intentionally not copied into this inference interface.
    result={k:deepcopy(original[k]) for k in ['day','start','end','contract']};result['candidates']=[]
    for i,r in enumerate(original['candidates']):
        row={k:deepcopy(r[k]) for k in PREDICTIVE if k in r};row.update(p_emit=r.get('probability'),emit_metadata={k:r.get(k) for k in META},y=None)
        if previous is not None:
            prev=previous['candidates'][i];assert (prev['side'],prev['emitted_at'],prev['center'])==(row['side'],row['emitted_at'],row['center'])
            row.update(q1_probability=prev.get('probability'),q1_metadata={k:prev.get(k) for k in META})
        result['candidates'].append(row)
    return result


def closed_targets(original,cutoff,previous=None):
    assert original['end']<cutoff,'current/unclosed outcomes forbidden'
    rows=original['candidates'];targets=[None]*len(rows);indices=[None]*len(rows)
    for side in ['H','L']:
        next_choice=None
        for i in reversed([i for i,r in enumerate(rows) if r['side']==side]):
            indices[i]=next_choice;targets[i]=None if not original['target_known'] else (rows[next_choice]['y'] if next_choice is not None else 0)
            should_stop=True if previous is None else query(previous['candidates'][i],1,original['end'])[0]
            if should_stop:next_choice=i
    return targets,indices


def training_day(original,cutoff,previous=None):
    targets,indices=closed_targets(original,cutoff,previous);result=prediction_day(original,previous)
    for key in ['target_known','target','first','first1m']:result[key]=deepcopy(original[key])
    for r,y,index in zip(result['candidates'],targets,indices):r.update(y=y,continuation_index=index)
    return result
