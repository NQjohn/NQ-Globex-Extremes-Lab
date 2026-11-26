"""Invented transport/artifacts only; no captured PDF or historical values."""
from datetime import date
from fractions import Fraction
import json
from pathlib import Path
import pytest

from scripts import extract_fed_pdf_text_r2_v54 as run

FREEZE = 'a'*40


def test_r2_only_changes_canonical_hash_and_versioned_artifact_names():
    root=Path(__file__).resolve().parents[1]
    old=(root/'scripts/extract_fed_pdf_text_r1_v54.py').read_text()
    new=(root/'scripts/extract_fed_pdf_text_r2_v54.py').read_text()
    expected=old.replace('391bd588b7f923f87f6e3306229714f37bd6a8ab2baa072bb21c8b274718ea86',
                         'dc6d07dd867e5014c4e1596c89786047868c4d4539c1195b947daff0099164d0')
    for before,after in (
        ('FED_POLICY_PDF_TEXT_R1_EXTRACTION_PROTOCOL.md','FED_POLICY_PDF_TEXT_R2_EOL_ADDENDUM_V54.md'),
        ('extract_fed_pdf_text_r1_v54.py','extract_fed_pdf_text_r2_v54.py'),
        ('test_extract_fed_pdf_text_r1_v54.py','test_extract_fed_pdf_text_r2_v54.py'),
        ('fed_pdf_text_r1_candidates_v54.json','fed_pdf_text_r2_candidates_v54.json'),
        ('fed_pdf_text_r1_extraction_v54.json','fed_pdf_text_r2_extraction_v54.json'),
        ('FED_PDF_TEXT_R1_CANDIDATES_V54','FED_PDF_TEXT_R2_CANDIDATES_V54'),
        ('FED_PDF_TEXT_R1_EXTRACTION_V54','FED_PDF_TEXT_R2_EXTRACTION_V54')):
        expected=expected.replace(before,after)
    assert new==expected


def put(root, path, value):
    p = root/path; p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(json.dumps(value).encode() if not isinstance(value, bytes) else value)


def environment(tmp_path, monkeypatch):
    monkeypatch.setattr(run, 'ROOT', tmp_path)
    docs=[]; cases=[]; public=[]; private=[]
    for i,(url,(day,_,kind)) in enumerate(run.parser.OBSERVED.items()):
        html='https://www.federalreserve.gov/newsevents/pressreleases/monetary'+day.strftime('%Y%m%d')+'a.htm'
        pdfpath=f'pdf{i}.json';htmlpath=f'html{i}.json'
        put(tmp_path,pdfpath,{'url':url,'result':'invented primary text'})
        put(tmp_path,htmlpath,{'url':html,'result':'invented HTML text'})
        doc={'url':url,'capture':pdfpath,'wrapper_sha256':run.sha((tmp_path/pdfpath).read_bytes()),'decoded_string_sha256':run.sha(b'invented primary text')}
        case={'url':html,'announcement_date':str(day),'capture_file':htmlpath,'last_update_date':'2018-02-01' if i==0 else '2019-10-15','wrapper_sha256':run.sha((tmp_path/htmlpath).read_bytes()),'decoded_string_sha256':run.sha(b'invented HTML text')}
        docs.append(doc);cases.append(case);public.append(dict(case))
        private.append({'url':html,'status':'parsed','parsed':{'url':html,'initial_announcement_date':str(day),'target_lower_pct':'57/8','target_upper_pct':'33/4'}})
    private += [{'url':f'invented-{i}','status':'parsed','parsed':{}} for i in range(73)]
    put(tmp_path,run.FORMAT,{'supplemental_primary_documents':docs,'html_update_cases':cases})
    put(tmp_path,run.HTML_PRIVATE,{'records':private})
    put(tmp_path,run.HTML_PUBLIC,{'records':public,'parsed':75,'failed':0})
    for p in ('src/data/fed_policy_pdf_v54.py','src/data/fed_policy_v54.py','docs/FED_POLICY_PDF_EXTRACTION_V54_PROTOCOL.md',run.PROTOCOL,run.SCRIPT,run.TESTS,'docs/FED_POLICY_PDF_TEXT_ONLY_METHOD_REVIEW_V54.md'):
        put(tmp_path,p,b'invented frozen source')
    bindings={p:run.sha((tmp_path/p).read_bytes()) for p in run.BINDINGS}
    monkeypatch.setattr(run,'BINDINGS',bindings)
    blobs={p.relative_to(tmp_path).as_posix():p.read_bytes() for p in tmp_path.rglob('*') if p.is_file()}
    monkeypatch.setattr(run,'git_bytes',lambda freeze,path:blobs[path])
    calls=[]
    def parse(text,url,*,observed_urls):
        calls.append(url);day,_,kind=run.parser.OBSERVED[url]
        return {'target_lower_pct':Fraction(57,8),'target_upper_pct':Fraction(33,4),
                'directive_effective_date':date(2019,10,15) if day.year==2019 else None,
                'source_kind':kind,'route':'invented_primary','route_locators':[{'line':3,'page':0}],
                'printed_header_locators':[{'line':0,'page':0}], 'rendered_page_spans':[],
                'pages_observed':4 if day.year==2018 else 2,'lines_observed':8}
    monkeypatch.setattr(run.parser,'parse_snapshot',parse)
    return docs,cases,calls


@pytest.mark.parametrize('freeze',['',None,'HEAD','b'*39,run.PDF_FREEZE])
def test_new_full_protocol_freeze_guard_before_input_reads(tmp_path,monkeypatch,freeze):
    monkeypatch.setattr(run,'ROOT',tmp_path)
    with pytest.raises(ValueError):run.preflight(freeze)


@pytest.mark.parametrize('target',['protocol','input','pdf_wrapper','html_wrapper'])
def test_frozen_input_and_wrapper_tampering_precedes_parser(tmp_path,monkeypatch,target):
    docs,cases,calls=environment(tmp_path,monkeypatch)
    path={'protocol':run.PROTOCOL,'input':run.HTML_PRIVATE,'pdf_wrapper':docs[0]['capture'],'html_wrapper':cases[0]['capture_file']}[target]
    with (tmp_path/path).open('ab') as f:f.write(b' ')
    with pytest.raises(ValueError):run.extract(FREEZE)
    assert calls==[] and not (tmp_path/run.PRIVATE).exists()


def test_matching_both_pairs_preserves_distinct_dates_and_no_public_rates(tmp_path,monkeypatch):
    _,_,calls=environment(tmp_path,monkeypatch);run.extract(FREEZE)
    public=json.loads((tmp_path/run.PUBLIC).read_bytes())
    assert len(calls)==2 and public['agreed']==2 and public['failed']==0
    assert public['readiness'] is False and public['global_audit_passed'] is False
    octrow=public['records'][1]['provenance']
    assert octrow['initial_pdf_candidate']['event_date']=='2019-10-11'
    assert octrow['initial_pdf_candidate']['admissible_at'].startswith('2019-10-12T00:00')
    assert octrow['later_html_update_candidate']['event_date']=='2019-10-15'
    assert octrow['directive_effective_date']=='2019-10-15'
    def check(value):
        if isinstance(value,dict):
            assert not {'target_lower_pct','target_upper_pct','lower_literal','upper_literal'} & value.keys()
            for v in value.values():check(v)
        elif isinstance(value,list):
            for v in value:check(v)
    check(public)
    with pytest.raises(FileExistsError):run.extract(FREEZE)


def test_lower_bound_disagreement_fails_without_fallback(tmp_path,monkeypatch):
    _,_,calls=environment(tmp_path,monkeypatch)
    original=run.parser.parse_snapshot
    def disagree(*a,**k):return dict(original(*a,**k),target_lower_pct=Fraction(7))
    monkeypatch.setattr(run.parser,'parse_snapshot',disagree)
    run.extract(FREEZE)
    public=json.loads((tmp_path/run.PUBLIC).read_bytes())
    assert len(calls)==2 and public['agreed']==0 and public['failed']==2
    assert all('BOTH-bound' in r['error'] for r in public['records'])
    assert public['policy_events_built']==0


def test_decoded_identity_failure_preserved_without_parser(tmp_path,monkeypatch):
    docs,_,calls=environment(tmp_path,monkeypatch)
    # Wrapper is explicitly rebound only inside this synthetic fixture, while
    # the independent decoded identity remains stale.
    put(tmp_path,docs[0]['capture'],{'url':docs[0]['url'],'result':'changed invented text'})
    manifest=json.loads((tmp_path/run.FORMAT).read_bytes())
    manifest['supplemental_primary_documents'][0]['wrapper_sha256']=run.sha((tmp_path/docs[0]['capture']).read_bytes())
    put(tmp_path,run.FORMAT,manifest)
    run.BINDINGS[run.FORMAT]=run.sha((tmp_path/run.FORMAT).read_bytes())
    run.extract(FREEZE)
    public=json.loads((tmp_path/run.PUBLIC).read_bytes())
    assert len(calls)==1 and public['failed']==1
    assert 'decoded identity' in public['records'][0]['error']
