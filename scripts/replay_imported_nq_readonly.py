"""Run approved archived audits with legacy inputs read-only, reports in lab."""
import argparse
import builtins
import importlib
import io
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
LEGACY=Path('D:/Projets/Kestrel/source')
ALLOWED=['audit_nq_s01','audit_nq_i08','audit_nq_i09','audit_nq_i07']


def main():
    parser=argparse.ArgumentParser();parser.add_argument('audit',choices=ALLOWED);args=parser.parse_args()
    report=ROOT/'research/migrations/nq_20261127/replays'/args.audit
    assert not report.exists(),'Refuse overwrite of an existing migration replay'
    # Guard both ordinary open and Path.open. There is no writable alias or
    # junction into the source checkout and no mutation of its files.
    original_open=builtins.open;original_io=io.open
    def guarded(original):
        def call(file,mode='r',*a,**kw):
            if isinstance(file,(str,bytes,Path)) and any(x in mode for x in ['w','a','x','+']):
                p=Path(file).resolve()
                if p.is_relative_to(LEGACY):raise PermissionError('Migration replay forbids all source-checkout writes')
            return original(file,mode,*a,**kw)
        return call
    builtins.open=guarded(original_open);io.open=guarded(original_io)
    module=importlib.import_module('research.kestrel.'+args.audit)
    mapped=[]
    for name,loaded in list(sys.modules.items()):
        if not name.startswith('research.kestrel.'):continue
        for key,value in list(vars(loaded).items()):
            if isinstance(value,Path) and value.is_relative_to(ROOT/'data/databento'):
                candidate=LEGACY/value.relative_to(ROOT)
                if candidate.exists():setattr(loaded,key,candidate);mapped.append(dict(module=name,attribute=key,legacy_input=str(candidate)))
    core=importlib.import_module('research.kestrel.nq_n01');original_save=core.save
    def report_only(path,obj):
        path=Path(path)
        if not path.is_relative_to(ROOT/'research'):raise PermissionError('Audit attempted an unexpected non-report write')
        original_save(report/path.relative_to(ROOT/'research'),obj)
    core.save=report_only
    module.main()
    report.mkdir(parents=True,exist_ok=True)
    (report/'routing.json').write_text(json.dumps(dict(status='archived_audit_replayed_from_lab_with_source_write_guard',audit=args.audit,legacy_inputs=mapped,new_report_root=str(report),no_raw_data_copied=True),indent=2)+'\n',encoding='utf-8',newline='\n')
    print('Replay complete; source checkout writes forbidden; reports:',report,flush=True)


if __name__=='__main__':main()
