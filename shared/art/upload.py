#!/usr/bin/env python3
"""Lädt die fertigen Grafiken in den Cloudflare-KV-Speicher (nur neue und geänderte Dateien).
   python3 upload.py ORDNER [--stand N] [--probe]     Token aus CLOUDFLARE_API_TOKEN (Recht: Workers KV Storage bearbeiten)
   Kostenloser Tarif: höchstens 1000 Schreibvorgänge am Tag. Ausgetauschte Bilder unter einem neuen Stand laden und in ART_NEW (who-liked/index.html) eintragen."""
import base64, hashlib, json, os, re, sys, urllib.request
KV = 'https://api.cloudflare.com/client/v4/accounts/24683433accad503c2974de74a1038e5/storage/kv/namespaces/c2831f04a227429cb81d961dcd980641'
def api(way, path, data=None):
    h = {'Content-Type': 'application/json'}
    if os.environ.get('CLOUDFLARE_API_TOKEN'): h['Authorization'] = 'Bearer ' + os.environ['CLOUDFLARE_API_TOKEN']
    with urllib.request.urlopen(urllib.request.Request(KV + path, method=way, headers=h, data=data and json.dumps(data).encode()), timeout=120) as r: return json.load(r)
def main(src, dry, stand=1):
    vor = f'{stand}/' if stand > 1 else ''; have, cur = {}, ''
    while True:
        r = api('GET', '/keys?limit=1000' + (f'&cursor={cur}' if cur else '')); have.update({k['name']: (k.get('metadata') or {}).get('h') for k in r['result']}); cur = r['result_info'].get('cursor')
        if not cur: break
    todo = []
    for kind in ('avatar', 'frame', 'bg'):
        if not os.path.isdir(f'{src}/{kind}'): continue
        for f in sorted(os.listdir(f'{src}/{kind}')):
            if not re.fullmatch(r'[a-z0-9-]+\.(webp|avif)', f): continue
            b = open(f'{src}/{kind}/{f}', 'rb').read()
            if not b: continue   # wird gerade noch geschrieben
            h = hashlib.sha256(b).hexdigest()[:16]
            if have.get(f'{vor}{kind}/{f}') != h: todo.append((f'{vor}{kind}/{f}', b, h))
    print(len(have), 'vorhanden,', len(todo), 'zu laden,', round(sum(len(b) for _, b, _ in todo) / 1e6, 1), 'MB')
    if dry: return
    pack, size = [], 0
    for i, (k, b, h) in enumerate(todo):
        pack.append({'key': k, 'value': base64.b64encode(b).decode(), 'base64': True, 'metadata': {'h': h}}); size += len(b)
        if size > 12e6 or i == len(todo) - 1: r = api('PUT', '/bulk', pack); print(i + 1, r['success'], r.get('errors'), (r.get('result') or {}).get('unsuccessful_keys')); pack, size = [], 0
if __name__ == '__main__': main(sys.argv[1], '--probe' in sys.argv, int(sys.argv[sys.argv.index('--stand') + 1]) if '--stand' in sys.argv else 1)
