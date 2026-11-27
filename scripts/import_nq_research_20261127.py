"""Copy reviewed research files only, never touch the source checkout."""
import hashlib
import json
from pathlib import Path
import subprocess

ROOT=Path(__file__).resolve().parents[1]
MANIFEST=ROOT/'research/migrations/nq_20261127/inventory.json'


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    manifest=json.loads(MANIFEST.read_text());assert not manifest['collisions'];assert manifest['target_repo']=='https://github.com/NQjohn/NQ-Globex-Extremes-Lab.git'
    source=Path('D:/Projets/Kestrel/source');copied=[]
    # Reviewed numeric-key flags: synthetic C03 acceptance cases; probability
    # bins; aggregate context bins/errors; maximum OHLCV parity differences.
    reviewed={r['path'] for r in manifest['flagged_json']}
    for item in manifest['files']:
        name=item['path'];src=source/name;dst=ROOT/name
        assert sha(src)==item['sha256'],name
        assert name.startswith(('research/kestrel/','docs/NQ','docs/USER_HOD_LOD_PDF_REVIEW','docs/GITHUB_CI_REQUESTS_FIX'))
        assert src.suffix.lower() in ['.py','.md','.json','.csv'] and '/data/databento/' not in '/'+name
        assert not item['requires_content_review'] or name in reviewed
        if dst.exists():assert sha(dst)==sha(src),name
        else:
            dst.parent.mkdir(parents=True,exist_ok=True)
            with dst.open('xb') as f:f.write(src.read_bytes())
        assert sha(dst)==item['sha256'];copied.append(name)
    folder=MANIFEST.parent
    (folder/'copy_verification.json').write_text(json.dumps(dict(status='byte_identical_research_only_import',count=len(copied),source_HEAD=manifest['source_HEAD'],source_mutations=0,source_private_data_copied=False,proprietary_Pine_copied=False,files=copied,reviewed_numeric_key_flags=sorted(reviewed),historical_freezes_not_rewritten=True,unexecuted_S02_drafts_copied_as_drafts=True),indent=2)+'\n',encoding='utf-8',newline='\n')
    # Pure private-artifact routing is explicit and read-only. No symlink to a
    # writable legacy cache: new outputs stay under this laboratory checkout.
    (folder/'legacy_private_inputs.json').write_text(json.dumps(dict(legacy_read_only_root='D:/Projets/Kestrel/source/data/databento',new_output_root=str(ROOT/'data/databento'),raw_copy_permitted=False,historical_freeze_paths='preserved original absolute paths; provenance, not a certificate of migrated execution',future_S02_source_export_root='D:/Projets/Kestrel/source/data/databento/nq_source_access_20261127'),indent=2)+'\n',encoding='utf-8',newline='\n')
    print('Copied byte-identically:',len(copied),'research files; no source mutation',flush=True)


if __name__=='__main__':main()
