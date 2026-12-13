#!/usr/bin/env python3
"""Wikimedia Commons helper (search + safe download).
  python3 commons_tool.py search "query one" "query two"      -> prints title | size | licence
  python3 commons_tool.py get PROJECT_DIR list.txt              -> downloads 'name|File:Title.jpg' lines to PROJECT_DIR/img/name.jpg
Rules learned the hard way: Commons rate-limits hard (HTTP 429). Search ONE query at a time with pauses,
download through the standard thumbnail sizes (1920 / 1280) and only fall back to the original file.
"""
import sys, json, time, hashlib, os, urllib.parse, urllib.request
UA = {'User-Agent': 'DocumentarySkill/1.0 (educational documentary research)'}

def fetch(url, tries=5):
    for a in range(tries):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read()
        except Exception as e:
            if '404' in str(e): raise
            time.sleep(10 * (a + 1))
    raise RuntimeError('failed ' + url)

def search(q, n=8):
    p = {'action': 'query', 'format': 'json', 'generator': 'search', 'gsrsearch': q, 'gsrnamespace': 6, 'gsrlimit': n,
         'prop': 'imageinfo', 'iiprop': 'size|extmetadata'}
    r = json.loads(fetch('https://commons.wikimedia.org/w/api.php?' + urllib.parse.urlencode(p)))
    out = []
    for pg in sorted(r.get('query', {}).get('pages', {}).values(), key=lambda x: x.get('index', 0)):
        ii = pg['imageinfo'][0]; m = ii.get('extmetadata', {})
        out.append((pg['title'], ii['width'], ii['height'], m.get('LicenseShortName', {}).get('value', '?')))
    return out

def url_for(title, width=None):
    n = title.replace('File:', '').replace(' ', '_'); h = hashlib.md5(n.encode()).hexdigest(); q = urllib.parse.quote(n)
    if width is None: return f'https://upload.wikimedia.org/wikipedia/commons/{h[0]}/{h[:2]}/{q}'
    suf = q + ('.jpg' if n.lower().endswith(('.tif', '.tiff')) else '')
    return f'https://upload.wikimedia.org/wikipedia/commons/thumb/{h[0]}/{h[:2]}/{q}/{width}px-{suf}'

if __name__ == '__main__':
    if sys.argv[1] == 'search':
        for q in sys.argv[2:]:
            print('##', q)
            try:
                for t in search(q): print('  ', t[0][:110], f'{t[1]}x{t[2]}', '|', t[3])
            except Exception as e: print('   search failed (rate limit?) - wait 60s and retry:', e)
            time.sleep(12)
    elif sys.argv[1] == 'get':
        proj, lst = sys.argv[2], sys.argv[3]; os.makedirs(f'{proj}/img', exist_ok=True)
        for line in open(lst).read().strip().splitlines():
            name, title = [x.strip() for x in line.split('|', 1)]
            fn = f'{proj}/img/{name}.jpg'
            if os.path.exists(fn) and os.path.getsize(fn) > 1000: print('have', name); continue
            for w in (1920, 1280, None):
                try:
                    data = fetch(url_for(title, w), tries=3); open(fn, 'wb').write(data); print('ok', name, w or 'original', len(data)); break
                except Exception as e: print('  ', name, w, e); time.sleep(8)
            time.sleep(6)
