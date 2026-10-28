"""Capture real API evidence. Requires a running deployment; never fabricates results."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import urllib.error
import urllib.request

parser = argparse.ArgumentParser()
parser.add_argument('phase', choices=['crud', 'before', 'after'])
parser.add_argument('--base-url', default='http://127.0.0.1:5001')
args = parser.parse_args()
out = Path(__file__).resolve().parents[1] / 'evidence'
out.mkdir(exist_ok=True)
records = []


def request(method, path, payload=None, expected=200):
    data = None if payload is None else json.dumps(payload).encode()
    req = urllib.request.Request(args.base_url + path, data=data, method=method,
                                 headers={'Content-Type': 'application/json'})
    try:
        response = urllib.request.urlopen(req, timeout=10)
    except urllib.error.HTTPError as error:
        response = error
    with response:
        status, body = response.status, json.loads(response.read())
    records.append({'method': method, 'path': path, 'status': status, 'body': body})
    if status != expected:
        raise RuntimeError(f'{method} {path}: expected {expected}, got {status}')
    return body


request('GET', '/health')
if args.phase == 'crud':
    # Keep other messages intact: delete only the item created by this script.
    marker = 'CRUD evidence ' + datetime.now(timezone.utc).isoformat()
    request('POST', '/messages', {'message': marker}, expected=201)
    messages = request('GET', '/messages')['messages']
    index = next(i for i, item in enumerate(messages) if item['message'] == marker)
    request('POST', '/messages', {'message': ''}, expected=400)
    request('DELETE', f'/messages?index={index}')
    request('DELETE', '/messages?index=999999999', expected=404)
    final = request('GET', '/messages')
    if any(item['message'] == marker for item in final['messages']):
        raise RuntimeError('Deleted message still present')
elif args.phase == 'before':
    timestamp = datetime.now(timezone.utc).isoformat()
    saved = []
    for suffix in ('satu', 'dua'):
        result = request('POST', '/messages', {'message': f'Persistensi {suffix} {timestamp}'}, expected=201)
        saved.append(result['message'])
    request('GET', '/messages')
    (out / 'persistence-expected.json').write_text(json.dumps(saved, indent=2), encoding='utf-8')
else:
    expected = json.loads((out / 'persistence-expected.json').read_text(encoding='utf-8'))
    actual = request('GET', '/messages')['messages']
    if not all(item in actual for item in expected):
        raise RuntimeError('Persistence FAILED: a message is missing or changed')
    records.append({'persistence': 'PASS', 'verified_messages': expected})
result = {'captured_at': datetime.now(timezone.utc).isoformat(), 'base_url': args.base_url, 'checks': records}
filename = out / f'{args.phase}.json'
filename.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding='utf-8')
print(json.dumps(result, indent=2, ensure_ascii=False))
print(f'Saved: {filename}')
