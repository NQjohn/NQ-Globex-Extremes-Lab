"""Authorized primary extraction only; no chronology/features/self-approval."""
import argparse
from datetime import date, datetime
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.data import fed_policy_v54 as parser

FREEZE = 'd84b174dc0194997a0ea31d06c108914fe8b7a45'
PARSER_SHA = 'b44252bf90756875decd6503dbfe24ba2df2e0b8aa1a6ed99994def7b52d502c'
INVENTORY = ROOT/'data/manifests/fed_statement_url_inventory_2016_2024_v54.json'
PROBES = ROOT/'data/manifests/fed_statement_format_probe_v54.json'
PROBE_VALUES = ROOT/'data/processed/fed_policy_probe_v54.json'
CAPTURES = ROOT/'data/raw/public_fed_v54/statements_2016_2019'
PRIVATE = ROOT/'data/processed/fed_primary_candidates_2016_2019_v54.json'
PUBLIC = ROOT/'data/manifests/fed_primary_extraction_2016_2019_v54.json'

def sha(blob):
    return hashlib.sha256(blob).hexdigest()

def load(path):
    return json.loads(path.read_text(encoding='utf-8'))

def immutable(path, value):
    blob=(json.dumps(value,ensure_ascii=True,indent=2)+'\n').encode()
    if path.exists():
        if path.read_bytes()!=blob: raise ValueError('Immutable output differs: '+str(path))
    else:
        path.parent.mkdir(parents=True,exist_ok=True)
        with path.open('xb') as f: f.write(blob)

def serial(value):
    if isinstance(value,Fraction): return str(value)
    if isinstance(value,(date,datetime)): return str(value)
    if isinstance(value,dict): return {k:serial(v) for k,v in value.items()}
    if isinstance(value,(tuple,list)): return [serial(v) for v in value]
    return value

def bindings():
    if sha(Path(parser.__file__).read_bytes())!=PARSER_SHA: raise ValueError('Frozen parser SHA mismatch')
    for relative in ['src/data/fed_policy_v54.py','data/manifests/fed_statement_url_inventory_2016_2024_v54.json','docs/FED_POLICY_PRIMARY_CAPTURE_V54_PROTOCOL.md']:
        original=subprocess.check_output(['git','show',FREEZE+':'+relative],cwd=ROOT)
        working=(ROOT/relative).read_bytes()
        if relative==INVENTORY.relative_to(ROOT).as_posix():
            if original.replace(b'\r\n',b'\n')!=working.replace(b'\r\n',b'\n') or json.loads(original)!=json.loads(working):
                raise ValueError('Frozen inventory content differs')
            if sha(working)!=load(PROBE_VALUES)['inventory_sha256']:
                raise ValueError('Frozen raw probe inventory binding differs')
        elif original!=working:
            raise ValueError('Primary protocol freeze bytes differ: '+relative)
    inventory=load(INVENTORY)
    rows=[r for r in inventory['rows'] if r['announcement_date'][:4] in {'2016','2017','2018','2019'}]
    urls={r['primary_candidate_url'] for r in inventory['rows']}
    if len(rows)!=33: raise ValueError('Frozen early inventory count changed')
    rows=[dict(r,url=r['primary_candidate_url']) for r in rows]
    return rows,urls

def guard(url):
    rows,urls=bindings()
    day=parser.statement_date(url,urls)
    if not 2016<=day.year<=2019 or url not in {r['url'] for r in rows}: raise ValueError('Disjoint early source budget required')
    return day

def extract():
    rows,urls=bindings(); probes={r['url']:r for r in load(PROBES)['records']}
    previous=load(PROBE_VALUES)
    if previous['parser_sha256']!=PARSER_SHA: raise ValueError('Probe extraction parser mismatch')
    expected={r['url']:r['parsed'] for r in previous['records'] if r['status']=='parsed_pending_global_proof'}
    records=[]; metadata=[]
    for row in rows:
        url=row['url']; day=guard(url); probe=probes.get(url)
        path=ROOT/probe['capture_file'] if probe else CAPTURES/(day.isoformat()+'.tool.json')
        entry={'url':url,'announcement_date':day.isoformat(),'capture_file':path.relative_to(ROOT).as_posix(),'reused_probe':probe is not None,'readiness':False}
        try:
            blob=path.read_bytes(); envelope=json.loads(blob); text=envelope['result']
            entry.update(wrapper_sha256=sha(blob),decoded_string_sha256=sha(text.encode()),publisher_bytes_sha256=None)
            if envelope['url']!=url: raise ValueError('Capture source mismatch')
            if probe and (entry['wrapper_sha256']!=probe['wrapper_sha256'] or entry['decoded_string_sha256']!=probe['decoded_string_sha256']): raise ValueError('Immutable probe hash mismatch')
            if not probe and envelope['inventory_sha256']!=sha(INVENTORY.read_bytes()): raise ValueError('Capture inventory binding mismatch')
            if sha(Path(parser.__file__).read_bytes())!=PARSER_SHA: raise ValueError('Frozen parser SHA mismatch before parse')
            parsed=serial(parser.parse_snapshot(text,url,observed_urls=urls))
            if probe and parsed!=expected[url]: raise ValueError('Probe semantic parity mismatch')
            records.append({'url':url,'status':'parsed','parsed':parsed})
            entry.update(status='parsed',source_kind=parsed['source_kind'],printed_release_date=parsed['printed_release_date'],printed_release_time=parsed['printed_release_time'],printed_timezone=parsed['printed_timezone'],accepted_routes=[r['kind'] for r in parsed['range_routes']],printed_date_locators=parsed['printed_date_locators'],printed_clock_locators=parsed['printed_clock_locators'],route_locators=[{k:v for k,v in r.items() if k.endswith('locators')} for r in parsed['range_routes']],probe_semantic_parity=True if probe else None)
        except Exception as exc:
            error=type(exc).__name__+': '+str(exc); entry.update(status='failed',error=error);records.append({'url':url,'status':'failed','error':error})
        metadata.append(entry)
    common={'freeze_commit':FREEZE,'parser_sha256':PARSER_SHA,'inventory_sha256':sha(INVENTORY.read_bytes()),'readiness':False,'global_audit_passed':False}
    immutable(PRIVATE,dict(schema='FED_PRIMARY_CANDIDATES_2016_2019_V54',**common,records=records))
    frozen_inventory=subprocess.check_output(['git','show',FREEZE+':'+INVENTORY.relative_to(ROOT).as_posix()],cwd=ROOT)
    incidents={'pre_request':'Initial strict combined-inventory comparison rejected LF/CRLF only before any new body requests. Root authorized CRLF-to-LF byte equivalence plus exact JSON and existing raw probe hash binding, inventory only.','initial_extraction':'30 new records parsed; three old probes rejected only by orchestration datetime serialization parity (isoformat T versus frozen default=str space), not parser/source failure. Preserved exact R0 outputs; corrected orchestration serialization to original default=str. Frozen parser and raw source unchanged.'}
    preserved=[]
    for target in [PRIVATE,PUBLIC]:
        old=target.with_name(target.stem+'_R0'+target.suffix)
        if old.exists(): preserved.append({'path':old.relative_to(ROOT).as_posix(),'sha256':sha(old.read_bytes())})
    immutable(PUBLIC,dict(schema='FED_PRIMARY_EXTRACTION_2016_2019_V54',**common,private_candidates_sha256=sha(PRIVATE.read_bytes()),source_code_sha256=sha(Path(__file__).read_bytes()),probe_manifest_sha256=sha(PROBES.read_bytes()),probe_values_sha256=sha(PROBE_VALUES.read_bytes()),inventory_freeze_transport={'git_blob_raw_sha256':sha(frozen_inventory),'working_raw_sha256':sha(INVENTORY.read_bytes()),'crlf_to_lf_byte_equivalent':frozen_inventory.replace(b'\r\n',b'\n')==INVENTORY.read_bytes().replace(b'\r\n',b'\n'),'parsed_json_equal':json.loads(frozen_inventory)==load(INVENTORY)},technical_incidents=incidents,preserved_initial_attempts=preserved,records=metadata,attempted=len(metadata),parsed=sum(r['status']=='parsed' for r in metadata),failed=sum(r['status']=='failed' for r in metadata),policy_events_built=0,feature_cache_built=False,fits=0,scores=0,nq_2025_plus_price_rows_read=0,limits=['Tool renderings, not publisher bytes or original receipts.','Extraction success is not chronology/version/correction/ALL-midnight proof.']))
    print(json.dumps({k:load(PUBLIC)[k] for k in ['attempted','parsed','failed','readiness']}))

if __name__=='__main__':
    cli=argparse.ArgumentParser();cli.add_argument('--guard-url');cli.add_argument('--list',action='store_true');args=cli.parse_args()
    if args.guard_url: print(guard(args.guard_url).isoformat())
    elif args.list:
        rows,_=bindings(); print(json.dumps([{'url':r['url'],'day':r['announcement_date'],'probe':r['url'] in {p['url'] for p in load(PROBES)['records']}} for r in rows]))
    else: extract()
