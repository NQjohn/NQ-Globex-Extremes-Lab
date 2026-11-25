"""Metadata-only Databento availability/cost check. Cannot download paid data.

Credential: DATABENTO_API_KEY in environment or ignored project .env.
Only fixed pre-2025 NQ requests are quoted. No account key is logged.
"""
from pathlib import Path
import base64
import json
import os
import urllib.request
import urllib.parse
import urllib.error

ROOT = Path(__file__).resolve().parents[1]


def credential():
    key = os.environ.get('DATABENTO_API_KEY')
    if key: return key
    p = ROOT/'.env'
    if p.exists():
        for line in p.read_text(encoding='utf-8-sig').splitlines():
            if line.strip().startswith('DATABENTO_API_KEY='):
                return line.split('=', 1)[1].strip().strip('"\'')
    return None


def request_metadata(endpoint, params, key):
    allowed = {'metadata.list_schemas', 'metadata.get_dataset_range', 'metadata.get_cost'}
    if endpoint not in allowed: raise ValueError('Only free metadata endpoints allowed')
    query = urllib.parse.urlencode(params)
    req = urllib.request.Request('https://hist.databento.com/v0/'+endpoint+'?'+query,
        headers={'Authorization': 'Basic '+base64.b64encode((key+':').encode()).decode(),
                 'Accept': 'application/json', 'User-Agent': 'NQ-Globex-Research/0.1'})
    try:
        with urllib.request.urlopen(req, timeout=30) as response:
            return json.load(response)
    except urllib.error.HTTPError as error:
        # Do not echo provider bodies or request headers, even on authentication failure.
        return {'http_status': error.code, 'status': 'metadata_request_failed'}
    except Exception:
        return {'status': 'transport_error'}


def main():
    key = credential()
    dest = ROOT/'data/manifests/order_flow_quotes_v18.json'
    if dest.exists(): raise FileExistsError('Preserve prior quote; version a new request')
    if not key:
        print('No credential configured; no request sent, no money spent.')
        return
    results = {}
    for endpoint in ['metadata.list_schemas', 'metadata.get_dataset_range']:
        results[endpoint] = request_metadata(endpoint, {'dataset': 'GLBX.MDP3'}, key)
    quotes = []
    # Same raw contract and aligned windows; compare separately, never sum redundant feeds.
    for label, end in [('one_session', '2024-02-02T22:00:00Z'),
                       ('one_week', '2024-02-09T22:00:00Z'),
                       ('one_month', '2024-03-01T22:00:00Z')]:
        for schema in ['trades', 'mbp-10']:
            start = '2024-02-04T23:00:00Z' if label == 'one_week' else '2024-02-01T23:00:00Z'
            params = dict(dataset='GLBX.MDP3', symbols='NQH4', stype_in='raw_symbol',
                          schema=schema, start=start, end=end)
            quotes.append(dict(label=label, params=params,
                estimated_usd=request_metadata('metadata.get_cost', params, key)))
    results.update(quotes=quotes, paid_downloads=0, budget_context_usd=150,
                   note='Quotes only. No purchase authorized by this script; MBP includes trades.')
    dest.write_text(json.dumps(results, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(results, indent=2))


if __name__ == '__main__': main()
