"""Read-only external review of frozen saved source values, never body parsing.

Different chronology: sweep admission events into a metadata-only state map,
then locate the last unequal adjacent announcement pair at each required key.
No producer/auditor parser, resolver, PolicyEvent, feature or market imports.
"""
from datetime import date, datetime, time, timedelta, timezone
from fractions import Fraction
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
NY = ZoneInfo('America/New_York')
FREEZE = 'fae1e1f05e7f4bbe0a61486a57b415e7faa73283'
PROOF = 'data/manifests/fed_source_independent_proof_v54.json'
PRIVATE = 'data/processed/fed_source_candidate_versions_v54.json'
REPORT = 'results/FED_POLICY_SOURCE_GLOBAL_VERIFICATION_V54.json'
PROOF_SHA = 'c6f7f71dbaa396838955294b35bbfe3ebd6040164d3fe449c24934fad4c7a750'
PRIVATE_SHA = '366495c3c331328258e8d3a202bdfbe8a6f9f242606cfd19ed36c0e7af6e9288'
PARENT = 'data/processed/market_math_examples_v8.json'
PARENT_SHA = '0b303451b411f185df27ad3439529ae2e7949ad9befde25b568af6f3a51dc0c4'
CODE = {
 'scripts/audit_fed_source_v54.py':'96b55e6671ac2bf08f17600c336084439521af74bb2637b2f1ef370e2b029bbd',
 'tests/test_audit_fed_source_v54.py':'4ca9bd5c867270b13de388763c09d833fa5048f26574b5acf46566622db52d78',
 'docs/FED_POLICY_GLOBAL_SOURCE_AUDIT_V54_PROTOCOL.md':'0ff4838402b46293dca6185f2825906c6ed4ddc590fed2fd2afe48b28f54a3a5',
}


def require(condition, message):
    if not condition:raise ValueError(message)


def sha(raw):return hashlib.sha256(raw).hexdigest()


def path(relative):
    resolved=(ROOT/relative).resolve()
    require(resolved.is_relative_to(ROOT.resolve()),'Path outside workspace')
    return resolved


def read_bound(relative, expected):
    raw=path(relative).read_bytes()
    require(sha(raw)==expected,'SHA mismatch: '+relative)
    return raw


def opaque_sha(relative):
    """Stream opaque file bytes into SHA only: never JSON/price decoding."""
    digest=hashlib.sha256()
    with path(relative).open('rb') as stream:
        for chunk in iter(lambda:stream.read(1024*1024),b''):digest.update(chunk)
    return digest.hexdigest()


def canonical_contract():
    """Canonical interface constants, without any admission/pass flag."""
    return {'evidence_level':'conditional dated-primary-text documentary support',
            'counts':{'versions':77,'midnight_joins':2065,'training_midnights':514,'validation_rows':1551}}


def next_midnight(day):
    return datetime.combine(date.fromisoformat(str(day))+timedelta(days=1),time(),NY)


def canonical_cut(session, cutoff):
    require(isinstance(cutoff,str),'Cutoff must be serialized metadata')
    suffix=re.split('[T ]',cutoff,maxsplit=1)[-1]
    require(not any(any(c!='0' for c in digits) for digits in re.findall(r'[.,](\d+)',suffix)),
            'Nonzero fractional cutoff')
    stamp=datetime.fromisoformat(cutoff)
    require(stamp.tzinfo is not None,'Naive cutoff')
    local=stamp.astimezone(NY)
    require(local.date().isoformat()==session and local.time().replace(tzinfo=None)==time()
            and '2017-01-01'<=session<='2024-12-31','Wrong research midnight')
    return local


def saved_pair(version):
    # This converts already frozen source values, never tokens from a body.
    pair=tuple(Fraction(value) for value in version['pair'])
    require(len(pair)==2 and 0<=pair[0]<pair[1],'Unknown saved pair')
    return pair


def normalized_join(row):
    """Compare aware instants, preserving source JSON bytes and all fields."""
    result=dict(row)
    for field in ('cutoff','active_target_available_at','available_at'):
        value=result[field]
        require(isinstance(value,str),'Serialized aware join time required')
        suffix=re.split('[T ]',value,maxsplit=1)[-1]
        require(not any(any(c!='0' for c in digits) for digits in re.findall(r'[.,](\d+)',suffix)),
                'Nonzero fractional join time')
        stamp=datetime.fromisoformat(value)
        require(stamp.tzinfo is not None,'Naive join time')
        result[field]=stamp.astimezone(timezone.utc).isoformat()
    return result


def equal_join_values(rebuilt,saved):
    return len(rebuilt)==len(saved) and all(normalized_join(a)==normalized_join(b) for a,b in zip(rebuilt,saved))


def check_anchor_metadata(lines,anchor,route):
    """Positive action/authorization and target-route locators are separate.

    The frozen source auditor already parses/attests the target clause. Here
    inspect ONLY the declared masked prefix and its ordering, never its rates.
    """
    anchor_line=anchor['line']
    require(anchor_line in lines and bool(route['locators']),'Missing anchor/target locator')
    prefix=' '.join(anchor['masked_lead_in'].split())
    raw=' '.join(lines[anchor_line][4].split())
    require(re.sub(r'\d','#',raw[:len(prefix)])==prefix,'Positive anchor prefix differs')
    first=min(loc['line'] for loc in route['locators'])
    if anchor['kind']=='operative':
        require(route['kind']=='operative' and first==anchor_line,'Operative actor/route order differs')
    else:
        require(anchor['kind']=='authorization' and route['kind']=='authorized_directive'
                and first>=anchor_line,'Authorization/target order differs')
        if first==anchor_line:
            require(raw.find('Effective ',len(prefix))>=len(prefix),'Directive precedes authorization')


def sweep(versions, keys):
    """Metadata admission sweep, avoiding the original per-query resolver."""
    queue=sorted(versions,key=lambda v:(next_midnight(v['event_date']),v['id']))
    cursor=0;state={};output=[];selected_ids=set();seen_events=set();previous_cut=None
    for session,serialized in keys:
        cut=canonical_cut(session,serialized)
        require(previous_cut is None or cut>previous_cut,'Nonchronological/duplicate sweep key')
        previous_cut=cut
        while cursor<len(queue) and next_midnight(queue[cursor]['event_date'])<=cut:
            version=queue[cursor];cursor+=1
            announced=version['announcement_date'];event=version['event_date']
            require(event>=announced,'Version before announcement')
            require((announced,event) not in seen_events,'Unordered duplicate version day')
            seen_events.add((announced,event))
            # Queue order establishes newest admissible version, without
            # accessing payloads while earlier versions are superseded.
            state[announced]=version
        ordered=[state[d] for d in sorted(state)]
        require(bool(ordered),'No policy evidence')
        pairs=[saved_pair(v) for v in ordered]
        transitions=[i+1 for i,(left,right) in enumerate(zip(pairs,pairs[1:])) if left!=right]
        require(bool(transitions),'Observed change seed unavailable')
        change=ordered[transitions[-1]]['announcement_date']
        active=ordered[-1];last_evidence=max(v['event_date'] for v in ordered)
        selected_ids.update(v['id'] for v in ordered)
        output.append(dict(session=session,cutoff=cut.isoformat(),active_id=active['id'],
            announcement_date=active['announcement_date'],active_version_event_date=active['event_date'],
            upper_pct=str(pairs[-1][1]),change_date=change,
            age=(cut.date()-date.fromisoformat(change)).days,
            active_target_available_at=next_midnight(active['event_date']).isoformat(),
            evidence_latest_event_date=last_evidence,available_at=next_midnight(last_evidence).isoformat()))
    return output,selected_ids


def wrapper(record, key, raw_hashes):
    relative=record[key]
    require(relative.startswith('data/raw/public_fed_v54/'),'Unexpected raw source directory')
    raw=read_bound(relative,record['wrapper_sha256']);obj=json.loads(raw)
    require(isinstance(obj['result'],str),'Missing exact tool string')
    require(sha(obj['result'].encode())==record['decoded_string_sha256'],'Decoded string SHA differs')
    if 'url' in record:require(obj.get('url')==record['url'],'Raw URL identity differs')
    raw_hashes[relative]=record['wrapper_sha256']
    return obj['result']


def verifier_preflight(freeze):
    require(isinstance(freeze,str) and re.fullmatch('[0-9a-f]{40}',freeze),'Full verifier freeze required')
    for relative in ('scripts/verify_fed_source_proof_v54.py','tests/test_verify_fed_source_proof_v54.py',
                     'docs/FED_POLICY_SOURCE_PROOF_VERIFIER_V54_PROTOCOL.md'):
        raw=path(relative).read_bytes()
        require(raw==subprocess.check_output(['git','show',freeze+':'+relative],cwd=ROOT),'Verifier freeze differs')


def verify(verifier_freeze):
    verifier_preflight(verifier_freeze)
    proof=json.loads(read_bound(PROOF,PROOF_SHA))
    private=json.loads(read_bound(PRIVATE,PRIVATE_SHA))
    require(proof['private_sha256']==PRIVATE_SHA,'Proof private binding differs')
    require(proof['freeze_commit']==private['freeze_commit']==FREEZE,'Source freeze differs')
    for relative,digest in CODE.items():
        raw=read_bound(relative,digest)
        frozen=subprocess.check_output(['git','show',FREEZE+':'+relative],cwd=ROOT)
        require(raw==frozen,'Audit freeze bytes differ')
    require(proof['audit_code_sha256']==CODE['scripts/audit_fed_source_v54.py'],'Proof code binding differs')
    inputs={relative:json.loads(read_bound(relative,digest)) for relative,digest in proof['input_hashes'].items()}
    require(not proof['errors'] and not private['errors'],'Saved source errors')
    require(proof['joins_attempted']==proof['joins_reconstructed']==2065 and not proof['prejoin_blocked'],
            'Upstream/join proof incomplete')
    for item in (proof,private):
        require(item['readiness'] is False and item['global_audit_passed'] is False,'Original pending flags changed')
        require(item['visual_verification']=='PENDING' and item['historical_bytes_certified'] is False
                and item['correction_absence_proven'] is False,'Unsupported source certificate')
        require(item['policy_events_built']==item['fits']==item['scores']==0 and item['features_built'] is False,
                'Unexpected downstream work')
    def entry(fragment):
        matches=[value for relative,value in inputs.items() if fragment in relative]
        require(len(matches)==1,'Ambiguous frozen input identity: '+fragment)
        return matches[0]
    inv=entry('fed_statement_url_inventory_2016_2024')['rows']
    html=entry('fed_primary_extraction_2016_2024')['records']
    html_values=entry('fed_primary_candidates_2016_2024')['records']
    pdf_values=entry('fed_pdf_text_r2_candidates')['records']
    pdf_public=entry('fed_pdf_text_r2_extraction')['records']
    formatting=entry('fed_policy_version_pdf_format_review')
    scope=entry('fed_ancillary_scope_reconciliation')
    correction=entry('fed_policy_correction_discovery')
    graph=entry('cpi_required_midnights')
    expected_html={r['primary_candidate_url'] for r in inv}
    expected_pdf={r['url'] for r in formatting['supplemental_primary_documents']}
    require(len(inv)==len(expected_html)==75 and len(expected_pdf)==2,'Complete inventory identity')
    for rows,expected in ((html,expected_html),(html_values,expected_html),(pdf_values,expected_pdf),
                           (pdf_public,expected_pdf),(proof['positive_fields'],expected_html|expected_pdf)):
        require(len(rows)==len(expected) and {r['url'] for r in rows}==expected,'Source set differs')
    require(all(r['positive_identity_and_pair'] for r in proof['positive_fields']),'Positive identity incomplete')
    versions=private['versions'];by_url={v['source_url']:v for v in versions}
    require(len(versions)==len(by_url)==77 and set(by_url)==expected_html|expected_pdf,'Version set differs')
    require(len({v['id'] for v in versions})==77,'Duplicate version ID')
    raw_hashes={};snapshots={}
    for record in html:
        snapshots[record['url']]=wrapper(record,'capture_file',raw_hashes)
    for record in formatting['supplemental_primary_documents']:
        snapshots[record['url']]=wrapper(record,'capture',raw_hashes)
    producer={r['url']:r['parsed'] for r in html_values}
    pdf_producer={r['url']:r['parsed_pdf'] for r in pdf_values}
    prefixes=entry('fed_source_audit_masked_leadins')['records']
    anchors={r['url']:r['lead_ins'] for r in prefixes}
    route_counts={};updates={r['url']:r['last_update_date'] for r in formatting['html_update_cases']}
    require(set(updates)=={u for u in expected_html if '20180131' in u or '20191011' in u},'Known update set differs')
    for url,version in by_url.items():
        known=producer[url] if url in producer else pdf_producer[url]
        require(saved_pair(version)==tuple(Fraction(known[k]) for k in ('target_lower_pct','target_upper_pct')),
                'Saved pair differs from frozen source extraction')
        require(version['announcement_date']==known['initial_announcement_date'],'Announcement identity differs')
        expected_event=updates.get(url,version['announcement_date'])
        require(version['event_date']==expected_event,'Version date differs')
        text=snapshots[url]
        # Locator/coverage metadata only: NEVER parse a rate clause from text.
        matches=list(re.finditer(r'^L(\d+)(?:@P(\d+)(?:-(\d+))?)?: ?(.*)$',text,re.M))
        total=re.search(r'Total lines: (\d+)',text)
        require(total is not None and [int(m[1]) for m in matches]==list(range(int(total[1]))),
                'Incomplete source locator coverage')
        lines={int(m[1]):m for m in matches}
        require(len(version['routes'])==1,'Unexpected positive route cardinality')
        route=version['routes'][0];route_counts[route['kind']]=route_counts.get(route['kind'],0)+1
        for loc in route['locators']:
            require(loc['line'] in lines,'Positive locator missing')
            if url in expected_pdf:
                require(loc['start_page']==int(lines[loc['line']][2])
                        and loc['end_page']==int(lines[loc['line']][3] or lines[loc['line']][2]),'PDF route span differs')
                if '20180131' in url:require(loc['end_page']<2,'Mutable appendix entered primary route')
        if url in expected_html:
            require(len(anchors[url])==1,'Missing masked positive anchor')
            check_anchor_metadata(lines,anchors[url][0],route)
        else:
            corresponding=next(u for u in expected_html if by_url[u]['announcement_date']==version['announcement_date'])
            require(saved_pair(version)==saved_pair(by_url[corresponding]),'PDF/HTML BOTH bounds differ')
    require(route_counts=={'operative':74,'authorized_directive':3},'Positive route totals differ')
    notices=scope['main_statement_notice_reconciliation']['records']
    require(len(notices)==75 and {r['url'] for r in notices}==expected_html,'Notice coverage differs')
    for record in notices:
        text=wrapper(record,'capture_file',raw_hashes)
        lines=[int(m[1]) for m in re.finditer(r'^L(\d+): ?(.*)$',text,re.M)
               if re.search(r'NOTE|correct|revis|Last Update:',m[2],re.I)]
        require(lines==[n['line'] for n in record['notices']],'Notice locator set differs')
    require(sum(len(r['notices']) for r in notices)==148,'Notice line total differs')
    require(len(scope['requested_observations'])==38 and len(scope['supplemental_early_observations'])==10,
            'Ancillary observation coverage differs')
    require(all(r['eligible_as_primary_target_statement'] is False for r in scope['requested_observations']),
            'Unresolved ancillary eligibility')
    for record in scope['capture_registry']:wrapper(record,'path',raw_hashes)
    blob=read_bound(correction['capture_file'],correction['wrapper_sha256'])
    require(sha(json.loads(blob)['result'].encode())==correction['decoded_string_sha256'],'Correction wrapper differs')
    raw_hashes[correction['capture_file']]=correction['wrapper_sha256']
    keys=[(r['session'],r['cutoff']) for r in graph['rows']]
    canonical=[(s,canonical_cut(s,c).isoformat()) for s,c in keys]
    require(len(keys)==len(set(canonical))==len({s for s,_ in canonical})==2065
            and canonical==sorted(canonical) and sum(s<'2019-01-01' for s,_ in keys)==514,'Required key set differs')
    require(graph['source_sha256'][PARENT]==PARENT_SHA,'Historical graph parent differs')
    require(opaque_sha(PARENT)==PARENT_SHA,'Opaque historical parent file SHA differs')
    rebuilt,selected=sweep(versions,keys)
    require(equal_join_values(rebuilt,private['joins']),'Independent sweep join mismatch')
    require(rebuilt[0]['announcement_date']==rebuilt[0]['change_date']=='2016-12-14','December2016 seed differs')
    require(len(selected)==77,'Not all77 source versions contribute to required evidence')
    gap={d:{'id':j['active_id'],'event_date':j['active_version_event_date']} for j in rebuilt
         for d in [j['session']] if '2018-02-01'<=d<='2018-02-02' or '2019-10-12'<=d<='2019-10-16'}
    return dict(schema='FED_POLICY_SOURCE_GLOBAL_VERIFICATION_V54',source_audit_freeze=FREEZE,
        **canonical_contract(),
        verifier_freeze=verifier_freeze,global_audit_passed=True,conditional_r1_documentary_review_passed=True,
        forensic_historical_bytes_certified=False,visual_verification='PENDING',correction_absence_proven=False,
        input_proof_sha256=PROOF_SHA,input_private_sha256=PRIVATE_SHA,frozen_code_hashes=CODE,
        input_hashes={**proof['input_hashes'],PROOF:PROOF_SHA,PRIVATE:PRIVATE_SHA,PARENT:PARENT_SHA},raw_wrapper_hashes=raw_hashes,
        html_sources=75,pdf_sources=2,version_count=77,positive_routes=route_counts,
        joins_reconstructed=2065,joins_exactly_equal=2065,training_keys=514,evaluation_keys=1551,
        evidence_version_ids_selected=len(selected),seed_date='2016-12-14',known_update_gaps=gap,
        new_body_parsers_or_extractions=0,policy_events_built=0,features_built=False,fits=0,scores=0,
        market_price_rows_decoded=0,market_cache_hashed_without_decode=True,limitations=[
         'Approval applies only under the SAME conditional historical-dated-primary-content documentary assumption.',
         'Visual/layout/original-byte/receipt certification remains pending or unavailable; unlisted edits are not disproved.',
         'Correction and ancillary discovery is bounded, not exhaustive;18SEP href/bodies remain uncaptured but positively classified.',
         'No original source output flags were changed; this certificate applies only to conditional documentaryR1 admission.'])


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--verifier-freeze',required=True)
    parser.add_argument('--write-review',action='store_true');args=parser.parse_args()
    if args.write_review:require(not path(REPORT).exists(),'Preserve existing certificate')
    result=verify(args.verifier_freeze);result['verifier_sha256']=sha(Path(__file__).read_bytes())
    if args.write_review:
        with path(REPORT).open('x',encoding='utf-8',newline='\n') as stream:json.dump(result,stream,indent=2);stream.write('\n')
    print(json.dumps({k:result[k] for k in ('conditional_r1_documentary_review_passed','version_count','joins_exactly_equal')}))
