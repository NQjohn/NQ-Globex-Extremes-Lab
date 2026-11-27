"""Artifact guards used before selection and evaluation; no score changes."""
import json
from pathlib import Path
from . import nq_n01 as core
from . import nq_n10 as model

def verify():
    m=json.loads((model.OUT/'manifest.json').read_text())
    for key,p in [('source_sha256',Path(model.__file__)),('events_sha256',Path(model.__file__).with_name('nq_n10_events.py')),
        ('protocol_sha256',core.ROOT/'docs/NQ_N10_EVENT_PROTOCOL.md'),('control_manifest_sha256',model.control.OUT/'manifest.json')]:
        assert m[key]==core.digest(p),(key,p)
    model.control.verify_sources()
    return m

if __name__=='__main__':
    verify();model.select()
