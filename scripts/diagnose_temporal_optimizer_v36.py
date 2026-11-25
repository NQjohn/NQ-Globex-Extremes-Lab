"""Aggregate immutable 044 optimizer terminations, without refitting or scores."""
import hashlib,json
from collections import Counter
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
EXP='EXP-20261125-044'


def main():
    run=json.loads((ROOT/f'results/{EXP}.json').read_text())
    groups=[];messages=Counter();limits=0;successful=0;finite=0;total=0
    for kind in ['chronological','permuted']:
        for wm in ['W1','W2']:
            rows=json.loads((ROOT/f'data/processed/{EXP}_midnight_temporal_{kind}__deviations_{wm}_journal.json').read_text())
            fits={}
            for row in rows:
                if row['hod_zone'] is None:continue
                key=row['temporal_fit_cutoff']
                values={k:v for k,v in row.items() if k.startswith('temporal_optimizer_') or k in ['temporal_parameters_finite','temporal_nonconverged_parameters_usable']}
                if key in fits:assert fits[key]==values
                else:fits[key]=values
            assert len(fits)==72
            count=0
            for f in fits.values():
                message=f['temporal_optimizer_message'];messages[message]+=1
                success=f['temporal_optimizer_success'];status=f['temporal_optimizer_status']
                assert f['temporal_parameters_finite'] and f['temporal_optimizer_iterations']<=200
                if not success:
                    assert status==1 and f['temporal_optimizer_iterations']==200
                    assert 'ITERATIONS' in message.upper() and 'LIMIT' in message.upper()
                    assert f['temporal_nonconverged_parameters_usable']
                    limits+=1;count+=1
                else:
                    assert status==0 and not f['temporal_nonconverged_parameters_usable']
                    successful+=1
                finite+=1;total+=1
            groups.append(dict(method=kind,width_model=wm,fits=len(fits),iteration_limit_fits=count))
    assert total==finite==288 and limits==167 and successful==121
    result=dict(experiment_id=EXP,freeze=run['code_commit'],fits=total,finite_fits=finite,
        iteration_limit_fits=limits,optimizer_reported_success_fits=successful,
        groups=groups,optimizer_message_counts=dict(messages),
        completed_experiment_sha256=hashlib.sha256((ROOT/f'results/{EXP}.json').read_bytes()).hexdigest(),
        models_refitted=0,new_predictive_scores_calculated=False,final_test_opened=False)
    output=ROOT/'results/TEMPORAL_COVERAGE_V36_OPTIMIZER_DIAGNOSTIC.json'
    if output.exists():assert json.loads(output.read_text())==result
    else:output.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
