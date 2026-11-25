"""Add dates known in advance; retain every legacy feature and outcome unchanged."""
from pathlib import Path
import hashlib,json,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import pandas as pd
from src.features.advance_calendar_v16 import advance_features,COLUMNS
from src.cli import json_safe
ROOT=Path(__file__).resolve().parents[1]


def sha(p):
    with (ROOT/p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()


def main():
    src='data/processed/market_math_examples_v8.json';dest='data/processed/advance_calendar_examples_v16.json'
    if (ROOT/dest).exists():raise FileExistsError('Immutable feature cache')
    cfg='configs/macro_schedules_v16.json';schedules=json.loads((ROOT/cfg).read_text())
    rows=json.loads((ROOT/src).read_text());known=0
    for p in rows:
        assert p['session']<'2025-01-01'
        f,stamp=advance_features(p['session'],p['cutoff'],schedules);p['features'].update(f)
        if stamp is not None:
            assert stamp<=pd.Timestamp(p['cutoff'])
            p['feature_source_latest']=max(pd.Timestamp(p['feature_source_latest']),stamp) if p.get('feature_source_latest') else stamp
            known+=1
    (ROOT/dest).write_text(json.dumps(json_safe(rows),separators=(',',':'))+'\n')
    groups=json.loads((ROOT/'configs/market_math_feature_groups_v8.json').read_text());groups['advance_calendar']=COLUMNS
    gf='configs/advance_calendar_feature_groups_v16.json';(ROOT/gf).write_text(json.dumps(groups,indent=2)+'\n')
    parent='data/manifests/market_math_features_v8.json';evidence='data/manifests/omb_publication_evidence_v16.json'
    fm=dict(input=src,input_sha256=sha(src),output=dest,output_sha256=sha(dest),parent_feature_manifest=parent,
        parent_manifest_sha256=sha(parent),calendar_config=cfg,calendar_sha256=sha(cfg),
        evidence_manifest=evidence,evidence_sha256=sha(evidence),feature_groups=gf,feature_groups_sha256=sha(gf),
        rows=len(rows),known_rows=known,new_columns=COLUMNS,holdout_price_rows_read=0,
        exact_historical_pdf_bytes_certified=False,policy='Listed advance dates only, known-at fence; legacy features unchanged; no release values or realized rescheduling')
    (ROOT/'data/manifests/advance_calendar_features_v16.json').write_text(json.dumps(fm,indent=2)+'\n')
    print(json.dumps(fm,indent=2))


if __name__=='__main__':main()
