"""Additional domain/source guards without changing frozen N14 worker code."""
import json
from . import nq_n01 as core
from . import nq_n14 as model

def verify():
    model.verify();m=json.loads((model.control.OUT/'manifest.json').read_text())
    assert m['price_sha256']==core.digest(core.DATA) and m['calendar_sha256']==core.digest(core.CAL)
    g=json.loads((model.OUT/'domain_guard.json').read_text())
    assert g['source_manifest_sha256']==core.digest(model.OUT/'manifest.json')
    assert g['domain_amendment_sha256']==core.digest(core.ROOT/'docs/NQ_N14_DOMAIN_CLARIFICATION.md')

if __name__=='__main__':verify();model.select()
