#!/usr/bin/env python3
"""Checks every page in the sitemap before publishing. With --submit, tells Bing and other IndexNow engines about them."""
import json, pathlib, re, sys, urllib.request

DOCS = pathlib.Path(__file__).resolve().parent.parent / 'docs'
SITE = 'https://roamsquad.app/'
urls = re.findall(r'<loc>(.*?)</loc>', (DOCS / 'sitemap.xml').read_text())
bad, titles, descs, linked = [], {}, {}, set()

for url in urls:
    path = url.removeprefix(SITE)
    f = DOCS / path / 'index.html' if not path or path.endswith('/') else DOCS / path
    if not f.exists():
        bad.append(f'{path}: missing'); continue
    s = f.read_text()
    markup = re.sub(r'<script\b.*?</script>', '', s, flags=re.S)
    for link in re.findall(r'(?:href|src)="([^"#?:]+)[^":]*"', markup):
        to = (DOCS / link.lstrip('/') if link.startswith('/') else f.parent / link).resolve()
        if not to.exists(): bad.append(f'{path}: broken link {link}')
        linked.add(to / 'index.html' if to.is_dir() else to)
    image = re.search(r'og:image" content="https://roamsquad.app/(.*?)"', s)
    if not image or not (DOCS / image[1]).exists(): bad.append(f'{path}: no share picture')
    if path.endswith('.html'): continue
    if len(re.findall(r'<h1\b', markup)) != 1: bad.append(f'{path}: needs one h1')
    ids = re.findall(r'<[a-z0-9]+\b[^>]*?\sid="([^"]+)"', markup)
    twice = sorted({i for i in ids if ids.count(i) > 1})
    if twice: bad.append(f'{path}: id used twice, which can break the tool: {", ".join(twice)}')
    if re.search(r'&lt;/?(a|strong|em|br|p|li)\b', markup): bad.append(f'{path}: raw code showing in the text')
    for name, seen, found, most in (('title', titles, re.search(r'<title>(.*?)</title>', s), 78), ('description', descs, re.search(r'name="description" content="(.*?)"', s), 165)):
        if not found: bad.append(f'{path}: no {name}'); continue
        if found[1] in seen: bad.append(f'{path}: same {name} as {seen[found[1]]}')
        if len(found[1]) > most: bad.append(f'{path}: {name} is {len(found[1])} letters')
        seen[found[1]] = path or 'home'
    pin = re.search(r'media=\S*?img%2Fpins%2F(.*?)&', s)
    if pin and not (DOCS / 'img' / 'pins' / pin[1]).exists(): bad.append(f'{path}: no Pinterest picture')
    for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', s, re.S): json.loads(block)

for url in urls:
    f = (DOCS / url.removeprefix(SITE))
    if (f / 'index.html' if f.is_dir() else f).resolve() not in linked and url != SITE: bad.append(f'{url}: nothing links to it')
print(f'{len(urls)} pages checked, {len(bad)} problems', *bad, sep='\n')
if bad: sys.exit(1)

if '--submit' in sys.argv:
    key = next(p.stem for p in DOCS.glob('*.txt') if re.fullmatch(r'[0-9a-f]{32}', p.stem))
    body = json.dumps({'host': 'roamsquad.app', 'key': key, 'keyLocation': f'{SITE}{key}.txt', 'urlList': urls}).encode()
    request = urllib.request.Request('https://api.indexnow.org/indexnow', body, {'Content-Type': 'application/json; charset=utf-8'})
    print('submitted:', urllib.request.urlopen(request, timeout=20).status)
