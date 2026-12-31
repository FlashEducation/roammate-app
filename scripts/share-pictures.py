#!/usr/bin/env python3
"""Makes the picture shown when a guide is shared (needs Google Chrome and macOS sips). Usage: share-pictures.py [slug ...], or --all"""
import html, pathlib, runpy, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

ROOT = pathlib.Path(__file__).resolve().parent.parent
IMG, SVG = ROOT / 'docs' / 'img', (ROOT / 'docs' / 'icon.svg').read_text()
CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
CREDIT = {'sunset': 'Photo: Vyacheslav Argenberg, CC BY 4.0, cropped and tinted'}


def draw(p):
    slug, title, photo = p[0], p[2], p[5]
    page = f'''<style>*{{margin:0;box-sizing:border-box}}body{{width:1200px;height:630px;padding:64px 72px;color:#fff;font-family:-apple-system,Helvetica,Arial;display:flex;flex-direction:column;justify-content:space-between;background:linear-gradient(90deg,rgba(10,27,46,.9),rgba(10,27,46,.25)),url({(IMG / f"{photo}.jpg").as_uri()}) center/cover}}.l{{display:flex;align-items:center;gap:20px;font-size:42px;font-weight:800}}h1{{font-size:88px;line-height:1.04;letter-spacing:-.025em;font-weight:800;max-width:900px;text-wrap:balance}}p{{font-size:30px;font-weight:600;color:#67e8f9;display:flex;justify-content:space-between;align-items:end}}small{{font-size:17px;font-weight:400;color:#dbe5ee}}</style><div class=l>{SVG.replace("<svg ", "<svg width=72 height=72 ")}RoamMate</div><h1>{html.escape(title)}</h1><p>roamsquad.app<small>{CREDIT.get(photo, "")}</small></p>'''
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t); (t / 'p.html').write_text(page)
        subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--allow-file-access-from-files', f'--user-data-dir={t}/profile', '--window-size=1200,630', f'--screenshot={t}/p.png', (t / 'p.html').as_uri()], check=True, capture_output=True, timeout=40)
        subprocess.run(['sips', '-s', 'format', 'jpeg', '-s', 'formatOptions', '78', f'{t}/p.png', '--out', str(IMG / 'share' / f'{slug}.jpg')], check=True, capture_output=True)
    return slug


if __name__ == '__main__':
    sys.path.insert(0, str(ROOT / 'scripts'))
    pages = runpy.run_path(str(ROOT / 'scripts' / 'build-pages.py'))['PAGES']
    names = sys.argv[1:]
    todo = [p for p in pages if '--all' in names or p[0] in names or (not names and not (IMG / 'share' / f'{p[0]}.jpg').exists())]
    with ThreadPoolExecutor(4) as pool: print(len(list(pool.map(draw, todo))), 'share pictures made')
