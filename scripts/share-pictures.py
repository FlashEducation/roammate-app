#!/usr/bin/env python3
"""Makes the picture shown when a guide is shared (needs Google Chrome and macOS sips). Usage: share-pictures.py [--pins] [slug ...], or --all
--pins makes the tall ones for Pinterest."""
import html, pathlib, runpy, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

ROOT = pathlib.Path(__file__).resolve().parent.parent
IMG, SVG = ROOT / 'docs' / 'img', (ROOT / 'docs' / 'icon.svg').read_text()
CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
CREDIT = {'sunset': 'Photo: Vyacheslav Argenberg, CC BY 4.0, cropped and tinted'}


def draw(p):
    slug, title, photo = p[0], p[2], p[5]
    page = f'''<style>*{{margin:0;box-sizing:border-box}}body{{width:1200px;height:630px;padding:64px 72px;color:#fff;font-family:-apple-system,Helvetica,Arial;display:flex;flex-direction:column;justify-content:space-between;background:linear-gradient(90deg,rgba(10,27,46,.9),rgba(10,27,46,.25)),url({(IMG / f"{photo}.jpg").as_uri()}) center/cover}}.l{{display:flex;align-items:center;gap:20px;font-size:42px;font-weight:800}}h1{{font-size:88px;line-height:1.04;letter-spacing:-.025em;font-weight:800;max-width:900px;text-wrap:balance}}p{{font-size:30px;font-weight:600;color:#67e8f9;display:flex;justify-content:space-between;align-items:end}}small{{font-size:17px;font-weight:400;color:#dbe5ee}}</style><div class=l>{SVG.replace("<svg ", "<svg width=72 height=72 ")}Roamsquad</div><h1>{html.escape(title)}</h1><p>roamsquad.app<small>{CREDIT.get(photo, "")}</small></p>'''
    return shoot(page, 1200, 630, IMG / 'share' / f'{slug}.jpg', 78)


def pin(p):
    slug, title, line, photo = p[0], p[2], p[3], p[5]
    size = 104 if len(title) < 26 else 88 if len(title) < 40 else 76
    page = f'''<style>*{{margin:0;box-sizing:border-box}}body{{width:1000px;height:1500px;background:#0a1b2e;color:#fff;font-family:-apple-system,Helvetica,Arial;display:flex;flex-direction:column}}i{{display:block;height:880px;background:url({(IMG / f"{photo}.jpg").as_uri()}) center/cover}}div{{flex:1;padding:60px 68px 56px;display:flex;flex-direction:column}}h1{{font-size:{size}px;line-height:1.04;letter-spacing:-.025em;font-weight:800;text-wrap:balance}}p{{font-size:38px;line-height:1.35;color:#d5e3ee;margin-top:26px;text-wrap:pretty}}b{{margin-top:auto;display:flex;align-items:center;gap:18px;font-size:36px}}span{{margin-left:auto;color:#67e8f9;font-weight:600;font-size:32px}}small{{position:absolute;right:16px;top:848px;font-size:16px;text-shadow:0 1px 3px #000}}</style><i></i><small>{CREDIT.get(photo, "")}</small><div><h1>{html.escape(title)}</h1><p>{html.escape(line)}</p><b>{SVG.replace("<svg ", "<svg width=64 height=64 ")}Roamsquad<span>roamsquad.app</span></b></div>'''
    return shoot(page, 1000, 1500, IMG / 'pins' / f'{slug}.jpg', 70)


def shoot(page, w, h, to, quality):
    to.parent.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t); (t / 'p.html').write_text('<meta charset="utf-8">' + page)
        subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--allow-file-access-from-files', f'--user-data-dir={t}/profile', f'--window-size={w},{h}', f'--screenshot={t}/p.png', (t / 'p.html').as_uri()], check=True, capture_output=True, timeout=40)
        subprocess.run(['sips', '-s', 'format', 'jpeg', '-s', 'formatOptions', str(quality), f'{t}/p.png', '--out', str(to)], check=True, capture_output=True)


if __name__ == '__main__':
    sys.path.insert(0, str(ROOT / 'scripts'))
    pages = runpy.run_path(str(ROOT / 'scripts' / 'build-pages.py'))['PAGES']
    pins, names = '--pins' in sys.argv, [a for a in sys.argv[1:] if a != '--pins']
    folder, make = (IMG / 'pins', pin) if pins else (IMG / 'share', draw)
    todo = [p for p in pages if '--all' in names or p[0] in names or (not names and not (folder / f'{p[0]}.jpg').exists())]
    with ThreadPoolExecutor(4) as pool: print(len(list(pool.map(make, todo))), 'pictures made')
