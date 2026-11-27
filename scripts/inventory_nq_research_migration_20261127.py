"""Read-only source inventory; writes only a dedicated target migration manifest."""
import ast
import hashlib
import json
from pathlib import Path
import subprocess

SOURCE=Path('D:/Projets/Kestrel/source')
TARGET=Path(__file__).resolve().parents[1]
DEST=TARGET/'research/migrations/nq_20261127'
PREFIXES=('nq_','test_nq_','audit_nq_','close_nq_','complete_nq_','finalize_nq_','prepare_nq_','build_nq_','report_nq_','record_nq_','summarize_nq_','trace_nq_','analyze_nq_','acquire_nq_','archive_nq_')


def git(root,*args):return subprocess.check_output(['rtk','proxy','git',*args],cwd=root,text=True,encoding='utf-8').strip()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    tracked=set(git(SOURCE,'ls-files').splitlines());package=SOURCE/'research/kestrel';modules={p.stem for p in package.glob('*.py') if p.name.startswith(PREFIXES)};queue=list(modules);optional=set()
    while queue:
        m=queue.pop()
        for n in ast.walk(ast.parse((package/(m+'.py')).read_text(encoding='utf-8-sig'))):
            if isinstance(n,ast.ImportFrom) and n.level:
                names=[n.module.split('.')[0]] if n.module else [a.name for a in n.names]
                for name in names:
                    if name in ['r2_anticipation_study','r2_fakeout_study']:optional.add(name);continue
                    if (package/(name+'.py')).exists() and name not in modules:modules.add(name);queue.append(name)
    selected={f'research/kestrel/{m}.py' for m in modules}
    for p in (SOURCE/'docs').glob('NQ*.md'):selected.add(p.relative_to(SOURCE).as_posix())
    for name in ['docs/USER_HOD_LOD_PDF_REVIEW_2026-11-26.md','docs/GITHUB_CI_REQUESTS_FIX_2026-11-26.md','research/kestrel/c03_pilot_acceptance.json','research/kestrel/tradingview_volume_audit_20261126/source_manifest.json']:
        if (SOURCE/name).exists():selected.add(name)
    for p in package.glob('nq_*/*'):
        if p.is_file() and p.suffix in ['.json','.md','.csv'] and (p.relative_to(SOURCE).as_posix() in tracked or p.parent.name=='nq_source_access_20261127'):
            selected.add(p.relative_to(SOURCE).as_posix())
    records=[];flagged=[];collisions=[]
    price_keys={'open','high','low','close','target','prices','levels','center','centers','ohlcv'}
    for name in sorted(selected):
        p=SOURCE/name;flags=[]
        if p.suffix=='.json':
            try:
                obj=json.loads(p.read_text(encoding='utf-8-sig'));found=set()
                def scan(x):
                    if isinstance(x,dict):
                        for k,v in x.items():
                            if k.lower() in price_keys and isinstance(v,(int,float,list,dict)):found.add(k)
                            scan(v)
                    elif isinstance(x,list):
                        for v in x:scan(v)
                scan(obj);flags=sorted(found)
            except (ValueError,UnicodeError):flags=['invalid_json']
        if flags:flagged.append(dict(path=name,price_field_flags=flags))
        target=TARGET/name
        if target.exists() and sha(target)!=sha(p):collisions.append(name)
        records.append(dict(path=name,bytes=p.stat().st_size,sha256=sha(p),tracked_at_source=name in tracked,source_worktree_uncommitted=name not in tracked,requires_content_review=bool(flags),target_exists=target.exists()))
    DEST.mkdir(parents=True,exist_ok=True)
    result=dict(status='inventory_only_no_source_mutation_no_copy',source_repo=git(SOURCE,'remote','get-url','origin'),source_HEAD=git(SOURCE,'rev-parse','HEAD'),source_branch=git(SOURCE,'branch','--show-current'),source_status=git(SOURCE,'status','--short'),source_local_commits=git(SOURCE,'log','--format=%H %s','origin/codex/research-extremes-nq-gc..HEAD').splitlines(),target_repo=git(TARGET,'remote','get-url','origin'),target_HEAD=git(TARGET,'rev-parse','HEAD'),target_status_before=git(TARGET,'status','--short'),CI_requests_fix_already_ancestor=subprocess.run(['rtk','proxy','git','merge-base','--is-ancestor','9c0f4ded825e155263ead2944fbec854f1f01b5a','HEAD'],cwd=TARGET).returncode==0,files=records,file_count=len(records),python_modules=len(modules),optional_GC_R2_dependency_branches_not_selected=sorted(optional),flagged_json=flagged,collisions=collisions,excluded=['all Pine files','all data/databento raw and private ledgers','PDF originals/extracted text/screenshots','Kestrel REPRISE and whole PROJECT_STATE','Kestrel configs/indicator modules','two optional GC/R2 research branches'],future_private_input_policy='do not copy licensed raw caches; explicit read-only legacy paths, new outputs in laboratory')
    (DEST/'inventory.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
    print(json.dumps(dict(files=len(records),modules=len(modules),flagged=flagged,collisions=collisions,CI_requests_fix_already_ancestor=result['CI_requests_fix_already_ancestor']),ensure_ascii=False),flush=True)


if __name__=='__main__':main()
