"""Run the separately frozen Fed parser on seven immutable format probes only."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.data.fed_policy_v54 import parse_snapshot

ROOT=Path(__file__).resolve().parents[1]
FREEZE='2945f8b2c2b386b0205e186d6c1c6115a685e027'


def sha(path):
    return hashlib.sha256((ROOT/path).read_bytes()).hexdigest()


def main():
    code='src/data/fed_policy_v54.py'
    frozen=subprocess.check_output(['git','show',FREEZE+':'+code],cwd=ROOT)
    assert (ROOT/code).read_bytes()==frozen,'Frozen parser changed before real extraction'
    inventory='data/manifests/fed_statement_url_inventory_2016_2024_v54.json'
    probe='data/manifests/fed_statement_format_probe_v54.json'
    allow={r['primary_candidate_url'] for r in json.loads((ROOT/inventory).read_bytes())['rows']}
    captures=json.loads((ROOT/probe).read_bytes())['records']
    assert len(captures)==7
    private=ROOT/'data/processed/fed_policy_probe_v54.json'
    public=ROOT/'data/manifests/fed_policy_probe_extraction_v54.json'
    assert not private.exists() and not public.exists(),'Preserve earlier extraction outputs'
    candidates=[]; records=[]
    for capture in captures:
        path=capture['capture_file']
        assert sha(path)==capture['wrapper_sha256']
        wrapper=json.loads((ROOT/path).read_bytes()); text=wrapper['result']; url=capture['url']
        assert wrapper['url']==url and hashlib.sha256(text.encode('utf-8')).hexdigest()==capture['decoded_string_sha256']
        record=dict(url=url,capture_file=path,wrapper_sha256=sha(path),
                    decoded_string_sha256=capture['decoded_string_sha256'],readiness=False)
        try:
            parsed=parse_snapshot(text,url,observed_urls=allow)
        except ValueError as exc:
            candidates.append(dict(url=url,status='parse_failed',error=str(exc)))
            record.update(status='parse_failed',error=str(exc))
        else:
            candidates.append(dict(url=url,status='parsed_pending_global_proof',parsed=parsed))
            record.update(status='parsed_pending_global_proof',
                announcement_date=parsed['initial_announcement_date'].isoformat(),
                source_kind=parsed['source_kind'],
                route_kinds=[r['kind'] for r in parsed['range_routes']],
                target_locators=[r['target_locators'] for r in parsed['range_routes']],
                printed_date_locators=parsed['printed_date_locators'],
                printed_clock_locators=parsed['printed_clock_locators'])
        records.append(record)
    body=dict(schema='FED_POLICY_PROBE_EXTRACTION_V54',freeze_commit=FREEZE,
        parser_sha256=sha(code),inventory_sha256=sha(inventory),probe_manifest_sha256=sha(probe),
        readiness=False,records=candidates)
    private.write_text(json.dumps(body,indent=2,default=str)+'\n',encoding='utf-8')
    report=dict(schema='FED_POLICY_PROBE_EXTRACTION_PUBLIC_V54',freeze_commit=FREEZE,
        parser_sha256=sha(code),private_candidates_sha256=sha('data/processed/fed_policy_probe_v54.json'),
        captures=len(records),parsed=sum(r['status']=='parsed_pending_global_proof' for r in records),
        failed=sum(r['status']=='parse_failed' for r in records),records=records,
        readiness=False,global_audit_passed=False,policy_events_built=0,
        feature_cache_built=0,fits=0,scores=0,nq_2025_plus_price_rows_read=0,
        limitation='Seven format probes are not the complete policy chronology or all-midnight proof.')
    public.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:report[k] for k in ['captures','parsed','failed','readiness']}))


if __name__=='__main__':
    main()
