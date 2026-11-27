"""Separate validity revision; preserve original N12 source and worker."""
from pathlib import Path

def main():
    base=Path(__file__).parent;s=(base/'nq_n12.py').read_text()
    s=s.replace('from .nq_n12_bridge import prefix,posterior,bridges','from .nq_n12_bridge import prefix,posterior,bridges\nfrom .nq_n12_terminal import terminal_label')
    s=s.replace('nq_n12_20261126','nq_n12_r1_20261126')
    start=s.index('        # Labels and source RV');end=s.index("    core.save(PRIVATE/'development.json'",start)
    s=s[:start]+'''        # Q01 final quality is not a current feature; it gates future source labels only.
        trace[-1]['terminal_label_status']='not_known_Q01_or_missing_prefix'
        if c['target_known'] and ctx is not None:
            expected=np.concatenate([np.arange(r.s,r.e,300) for r in z.itertuples()])
            label=terminal_label(b,expected,c['contract'],c['scale'],ctx['P0'])
            trace[-1]['terminal_label_status']='admitted_complete_active_grid' if label is not None else 'rejected_terminal_grid'
            if label is not None:
                assert label['end']==c['end']
                history.append(dict(day=c['day'],end=c['end'],contract=c['contract'],Y=label['Y'],Q=label['Q'],D20=c['scale'],P0=ctx['P0'],close=label['close']))
''' +s[end:]
    s=s.replace('attempts_cumulative=36,new_level_methods=2',"terminal_sha256=core.digest(Path(__file__).with_name('nq_n12_terminal.py')),source_amendment_sha256=core.digest(core.ROOT/'docs/NQ_N12_TERMINAL_SOURCE_AMENDMENT.md'),attempts_cumulative=36,new_level_methods=2,invalid_initial_worker_preserved=True")
    needle="('control_manifest_sha256',control.OUT/'manifest.json')]:"
    assert needle in s
    s=s.replace(needle,"('control_manifest_sha256',control.OUT/'manifest.json'),('terminal_sha256',Path(__file__).with_name('nq_n12_terminal.py')),('source_amendment_sha256',core.ROOT/'docs/NQ_N12_TERMINAL_SOURCE_AMENDMENT.md')]:")
    with (base/'nq_n12_r1.py').open('x',encoding='utf8',newline='\n') as f:f.write(s)

if __name__=='__main__':main()
