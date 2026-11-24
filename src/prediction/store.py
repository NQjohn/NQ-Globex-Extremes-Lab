import hashlib
import json
from pathlib import Path


def save_once(path, payload):
    """Exclusive creation; outcomes must use a different path."""
    body = json.dumps(payload, sort_keys=True, indent=2, allow_nan=False) + "\n"
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("x", encoding="utf-8") as f:
        f.write(body)
    return hashlib.sha256(body.encode()).hexdigest()
