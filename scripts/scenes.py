#!/usr/bin/env python3
"""Draws the guides' own artwork into docs/img (needs Google Chrome and macOS sips). Usage: scenes.py [name ...]"""
import pathlib, random, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

IMG = pathlib.Path(__file__).resolve().parent.parent / 'docs' / 'img'
CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
W, H = 1400, 800


def sky(*stops):
    return '<defs><linearGradient id="s" x2="0" y2="1">' + ''.join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops) + f'</linearGradient></defs><rect width="{W}" height="{H}" fill="url(#s)"/>'

def disc(x, y, r, c, glow=.18):
    return ''.join(f'<circle cx="{x}" cy="{y}" r="{r * k}" fill="{c}" opacity="{glow}"/>' for k in (2.3, 1.6)) + f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>'

def ridge(seed, y, rise, step, c, snow=None):
    """A jagged range. Snow caps follow the peaks."""
    r = random.Random(seed); pts, x, up = [(-60, y)], -60, True
    while x < W + 60:
        x += r.uniform(.7, 1.3) * step
        pts.append((x, y - rise * r.uniform(.65, 1) if up else y - rise * r.uniform(.05, .3))); up = not up
    out = f'<path d="M-60 {H}L' + 'L'.join(f'{a:.0f} {b:.0f}' for a, b in pts) + f'L{W + 60} {H}Z" fill="{c}"/>'
    if snow:
        for i in range(1, len(pts) - 1, 2):
            (ax, ay), (px, py), (bx, by) = pts[i - 1:i + 2]; t = .3
            l, q = (px + (ax - px) * t, py + (ay - py) * t), (px + (bx - px) * t, py + (by - py) * t)
            m = (q[0] - l[0]) / 4
            out += f'<path d="M{px:.0f} {py:.0f}L{l[0]:.0f} {l[1]:.0f}L{l[0] + m:.0f} {l[1] - 14:.0f}L{l[0] + 2 * m:.0f} {l[1] + 12:.0f}L{l[0] + 3 * m:.0f} {q[1] - 14:.0f}L{q[0]:.0f} {q[1]:.0f}Z" fill="{snow}"/>'
    return out

def hill(y, amp, c, shift=0):
    d = f'M0 {H}L0 {y}'
    for i in range(4):
        x = i * W / 4; s = 1 if (i + shift) % 2 else -1
        d += f'Q{x + W / 8:.0f} {y + s * amp:.0f} {x + W / 4:.0f} {y:.0f}'
    return f'<path d="{d}L{W} {H}Z" fill="{c}"/>'

def pine(x, y, h, c):
    return ''.join(f'<path d="M{x} {y - h * a}l{h * b} {h * .36}h-{h * b * 2}Z" fill="{c}"/>' for a, b in ((1, .16), (.76, .22), (.52, .28))) + f'<rect x="{x - h * .03}" y="{y - h * .18}" width="{h * .06}" height="{h * .18}" fill="{c}"/>'

def pines(seed, n, y, lo, hi, c, skip=(0, 0)):
    r = random.Random(seed)
    return ''.join(pine(x, y + r.uniform(-6, 10), r.uniform(lo, hi), c) for x in (r.uniform(0, W) for _ in range(n)) if not skip[0] < x < skip[1])

def stars(seed, n, top=420):
    r = random.Random(seed)
    return ''.join(f'<circle cx="{r.uniform(0, W):.0f}" cy="{r.uniform(0, top):.0f}" r="{r.uniform(1, 2.8):.1f}" fill="#fff" opacity="{r.uniform(.4, 1):.2f}"/>' for _ in range(n))

def cloud(x, y, k, c='#fff', o=.9):
    return f'<g transform="translate({x} {y}) scale({k})" fill="{c}" opacity="{o}"><rect y="0" width="260" height="56" rx="28"/><circle cx="90" cy="2" r="48"/><circle cx="158" cy="-10" r="62"/></g>'

def waves(y, c, o=.5, n=5, seed=1):
    r = random.Random(seed)
    return ''.join(f'<rect x="{r.uniform(0, W - 200):.0f}" y="{y + i * 34 + r.uniform(-8, 8):.0f}" width="{r.uniform(70, 260):.0f}" height="6" rx="3" fill="{c}" opacity="{o}"/>' for i in range(n) for _ in range(3))

def towers(seed, y, lo, hi, c, light=None, wide=(60, 120)):
    r = random.Random(seed); x, out = -20, ''
    while x < W:
        w, h = r.uniform(*wide), r.uniform(lo, hi)
        out += f'<rect x="{x:.0f}" y="{y - h:.0f}" width="{w + 1:.0f}" height="{h + 400:.0f}" fill="{c}"/>'
        if light:
            for a in range(int(w // 24)):
                for b in range(int(h // 34)):
                    if r.random() < .42: out += f'<rect x="{x + 10 + a * 24:.0f}" y="{y - h + 16 + b * 34:.0f}" width="10" height="15" rx="2" fill="{light}" opacity=".85"/>'
        x += w
    return out

def person(x, y, h, c, arms=False):
    a = f'<path d="M{x - h * .1} {y - h * .66}l-{h * .16} -{h * .3}M{x + h * .1} {y - h * .66}l{h * .16} -{h * .3}" stroke="{c}" stroke-width="{h * .075}" stroke-linecap="round"/>' if arms else ''
    return f'<circle cx="{x}" cy="{y - h * .88}" r="{h * .11}" fill="{c}"/><path d="M{x - h * .15} {y}V{y - h * .62}a{h * .15} {h * .15} 0 0 1 {h * .3} 0V{y}Z" fill="{c}"/>{a}'

def car(x, y, k, c, glass='#cdeef7'):
    return f'<g transform="translate({x} {y}) scale({k})"><rect x="62" y="-150" width="190" height="16" rx="6" fill="#0a1b2e"/><rect x="78" y="-184" width="74" height="36" rx="7" fill="#f6b04b"/><rect x="158" y="-176" width="78" height="28" rx="7" fill="#e4576b"/><path d="M8 -60q2-22 24-26l28-6 28-36q8-12 24-12h112q16 0 26 14l30 38 26 8q18 6 18 26v24q0 10-10 10H16Q6-20 6-30Z" fill="{c}"/><path d="M84-94l20-26q4-6 12-6h38v32ZM166-126h54q8 0 12 6l20 26h-86Z" fill="{glass}"/><circle cx="82" cy="-20" r="28" fill="#0a1b2e"/><circle cx="82" cy="-20" r="12" fill="#cbd5e1"/><circle cx="252" cy="-20" r="28" fill="#0a1b2e"/><circle cx="252" cy="-20" r="12" fill="#cbd5e1"/></g>'

def palm(x, y, h, lean, c):
    tx, ty = x + lean, y - h
    out = f'<path d="M{x} {y}Q{x + lean * .2} {y - h * .55} {tx} {ty}" stroke="{c}" stroke-width="{h * .045}" fill="none" stroke-linecap="round"/>'
    for dx, dy, bx, by in ((-.5, .1, -.3, -.22), (-.4, .32, -.32, .0), (.5, .08, .3, -.24), (.42, .32, .34, -.02), (.12, -.3, .0, -.22), (-.2, -.24, -.12, -.24), (.05, .36, .12, .08)):
        out += f'<path d="M{tx} {ty}Q{tx + bx * h} {ty + by * h} {tx + dx * h} {ty + dy * h}Q{tx + bx * h * .8} {ty + by * h + h * .1} {tx} {ty}Z" fill="{c}"/>'
    return out


def lamp(x):
    """Height of the festival's string of lights at x."""
    a, b, c = (170, 260, 150) if x < 700 else (150, 40, 170); t = x % 700 / 700
    return (1 - t) ** 2 * a + 2 * t * (1 - t) * b + t * t * c + 9


SCENES = {
    'road': sky((0, '#2b6f9e'), (.55, '#f7c98b'), (1, '#f7c98b')) + disc(1010, 400, 62, '#fff1cf') + ridge(3, 500, 230, 130, '#5a86a3') + ridge(8, 520, 150, 100, '#3f6b80') + hill(520, 26, '#dba765') + hill(590, 30, '#c98b4d', 1)
        + '<path d="M690 512Q560 580 800 640T560 800H1010Q1130 700 880 630T712 512Z" fill="#33414f"/><path d="M702 520Q612 584 838 640T790 800" stroke="#fff1cf" stroke-width="7" stroke-dasharray="30 26" fill="none"/>' + car(300, 712, 1.05, '#22b8cf') + ''.join(f'<path d="M{x} {y}v-{h}m0 {h * .55}h-{h * .24}v-{h * .3}m{h * .24} {h * .2}h{h * .24}v-{h * .32}" stroke="#4d7a52" stroke-width="{h * .15}" stroke-linecap="round" stroke-linejoin="round" fill="none"/>' for x, y, h in ((140, 640, 130), (1210, 660, 170), (1040, 560, 70))),
    'camp': sky((0, '#0a1b2e'), (.6, '#1f4f72'), (1, '#e79a6b')) + stars(4, 130) + disc(1130, 150, 46, '#f8f3dc', .1) + ridge(5, 520, 250, 150, '#1b4059') + ridge(12, 560, 150, 110, '#143249') + pines(2, 26, 610, 90, 190, '#0d2637', (420, 980)) + hill(610, 14, '#0f2c3a')
        + '<path d="M700 470L470 690H930Z" fill="#f0883e"/><path d="M700 470L930 690H1000L740 470Z" fill="#c9652a"/><path d="M700 500L640 690H760Z" fill="#ffe3a3"/>' + person(1130, 712, 104, '#071521') + person(1196, 716, 96, '#071521') + '<path d="M1010 716q-34-30-4-70q4 22 18 24q-6-30 14-50q0 30 22 48t-6 48Z" fill="#ffb347"/><path d="M972 722h90" stroke="#5a3420" stroke-width="13" stroke-linecap="round"/>',
    'snow': sky((0, '#5fb0dc'), (1, '#e8f5fb')) + disc(260, 170, 54, '#fff7dd', .25) + ridge(21, 520, 390, 190, '#7aa3bf', '#fff') + ridge(9, 580, 210, 140, '#a9c8dc', '#fff') + hill(560, 36, '#eef7fc') + hill(650, 40, '#fff', 1) + pines(6, 16, 620, 80, 160, '#2d6173', (420, 1000))
        + '<path d="M0 210L1400 90" stroke="#33506a" stroke-width="5"/>' + ''.join(f'<g transform="translate({x} {210 - x * 120 / 1400:.0f})"><path d="M0 0v54" stroke="#33506a" stroke-width="5"/><rect x="-46" y="52" width="92" height="62" rx="14" fill="{c}"/><rect x="-34" y="62" width="68" height="26" rx="6" fill="#d7f0fa"/></g>' for x, c in ((300, '#e4576b'), (720, '#22b8cf'), (1130, '#f6b04b'))) + ''.join(f'<g transform="translate({x} {y}) rotate(14)">{person(0, 0, h, c)}<path d="M-{h * .5} 4h{h}" stroke="#0a1b2e" stroke-width="7" stroke-linecap="round"/><path d="M{h * .14} -{h * .45}l{h * .24} {h * .42}" stroke="#0a1b2e" stroke-width="5"/></g>' for x, y, h, c in ((610, 650, 100, '#e4576b'), (790, 700, 116, '#0e7490'))),
    'city': sky((0, '#141f45'), (.55, '#7a4a83'), (1, '#f39b6d')) + stars(9, 50, 260) + disc(1050, 380, 80, '#ffd9a0') + towers(4, 600, 120, 300, '#4a3d6e') + towers(17, 660, 120, 330, '#241f47', '#ffd27a') + '<rect y="640" width="1400" height="160" fill="#15193a"/>' + waves(662, '#f39b6d', .5, 4, 3)
        + '<path d="M0 640Q700 470 1400 640V664H0Z" fill="#0d1230"/>' + ''.join(f'<path d="M{x} 664V{640 - 85 * (1 - ((x - 700) / 700) ** 2) :.0f}" stroke="#0d1230" stroke-width="9"/>' for x in range(60, 1400, 80)) + ''.join(f'<circle cx="{x}" cy="{628 - 85 * (1 - ((x - 700) / 700) ** 2):.0f}" r="7" fill="#ffe3a3"/>' for x in range(100, 1400, 160)),
    'train': sky((0, '#79c3e6'), (1, '#fdeccb')) + cloud(180, 170, 1) + cloud(980, 120, .8) + ridge(14, 470, 220, 150, '#7fb0c4', '#fff') + hill(470, 34, '#8fc48a') + hill(540, 30, '#5fa572', 1)
        + ''.join(f'<path d="M{x} 800V640a70 70 0 0 1 140 0V800" fill="none" stroke="#b98b62" stroke-width="44"/>' for x in range(-40, 1400, 184)) + '<rect y="560" width="1400" height="30" fill="#8f6a49"/>'
        + ''.join(f'<g transform="translate({x} 0)"><rect y="432" width="330" height="122" rx="18" fill="#e4576b"/><rect y="520" width="330" height="16" fill="#fff" opacity=".85"/>' + ''.join(f'<rect x="{26 + i * 74}" y="454" width="54" height="46" rx="9" fill="#d5f1fb"/>' for i in range(4)) + '<circle cx="64" cy="556" r="15" fill="#22313f"/><circle cx="266" cy="556" r="15" fill="#22313f"/></g>' for x in (-60, 280, 620)) + '<path d="M960 432h180q100 10 130 122H960Z" fill="#c23f56"/><path d="M1120 452h26q56 10 80 52h-106Z" fill="#d5f1fb"/><rect x="984" y="454" width="54" height="46" rx="9" fill="#d5f1fb"/><rect x="960" y="520" width="296" height="16" fill="#fff" opacity=".85"/>',
    'boat': sky((0, '#3aa6d0'), (1, '#d9f3f5')) + disc(1120, 170, 58, '#fff4cc', .25) + cloud(160, 150, .9) + '<path d="M0 470Q160 340 330 470ZM980 470Q1180 300 1400 440V470Z" fill="#3d8f86"/><path d="M1130 470Q1260 370 1400 430V470Z" fill="#2c746f"/><rect y="466" width="1400" height="334" fill="#1289a7"/><rect y="600" width="1400" height="200" fill="#0e7490"/>' + waves(500, '#bdf0f5', .5, 8, 5)
        + '<g transform="translate(700 600)"><path d="M-210 0H220L160 84H-150Z" fill="#fff"/><path d="M-196 20H206L196 34H-186Z" fill="#e4576b"/><path d="M0 0V-360" stroke="#5a3e2b" stroke-width="13"/><path d="M14-350Q190-190 204-28H14Z" fill="#fff"/><path d="M-14-310Q-130-150-180-28H-14Z" fill="#f6b04b"/>' + person(-96, 4, 74, '#0a1b2e') + person(-46, 4, 80, '#8a3b4c') + person(128, 4, 72, '#0a1b2e') + '</g>',
    'reef': sky((0, '#5fd0e0'), (.5, '#1389a8'), (1, '#0a3b5c')) + ''.join(f'<path d="M{x} 0L{x - 190} 800H{x - 40}L{x + 80} 0Z" fill="#fff" opacity=".07"/>' for x in (300, 620, 900, 1260)) + hill(690, 34, '#0b3350') + hill(740, 26, '#082740', 1)
        + ''.join(f'<path d="M{x} 760q-6-{h * .5} 0-{h}M{x} {760 - h * .3}q-{h * .3}-10-{h * .34}-{h * .42}M{x} {760 - h * .4}q{h * .3}-10 {h * .32}-{h * .38}" stroke="{c}" stroke-width="22" stroke-linecap="round" fill="none"/>' for x, h, c in ((130, 190, '#e4576b'), (270, 130, '#f6b04b'), (1130, 170, '#f08a5d'), (1280, 220, '#e4576b')))
        + ''.join(f'<g transform="translate({x} {y}) scale({k})"><path d="M-40 0Q0-34 44 0Q0 34-40 0L-70-24V24Z" fill="{c}"/><circle cx="24" cy="-5" r="4.500" fill="#0a1b2e"/></g>' for x, y, k, c in ((360, 250, 1, '#ffd166'), (450, 310, .8, '#ffd166'), (330, 350, .7, '#ffd166'), (1090, 240, 1.1, '#f6b04b'), (1180, 330, .8, '#fff')))
        + ''.join(f'<g transform="translate({x} {y}) rotate({r})"><rect x="-70" y="-24" width="150" height="46" rx="23" fill="{c}"/><circle cx="104" cy="-4" r="25" fill="#f0c39a"/><rect x="104" y="-18" width="28" height="22" rx="7" fill="#0a1b2e"/><rect x="-44" y="-50" width="96" height="28" rx="14" fill="#f6b04b"/><path d="M-70-6L-170-24-176 2-70 14Z" fill="#0a1b2e"/></g>' for x, y, r, c in ((640, 330, -10, '#0a1b2e'), (800, 490, 6, '#123a5c'))) + ''.join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="#fff" stroke-width="4" opacity=".7"/>' for x, y, r in ((790, 230, 11), (806, 180, 16), (780, 120, 21), (950, 410, 10), (966, 360, 15))),
    'festival': sky((0, '#1c1240'), (.6, '#7b2d78'), (1, '#f0785a')) + stars(3, 60, 260) + ''.join(f'<path d="M{x} 250L{a} 800H{b}Z" fill="{c}" opacity=".22"/>' for x, a, b, c in ((520, 40, 300, '#22d3ee'), (620, 420, 620, '#ffd166'), (780, 760, 980, '#ff7aa8'), (880, 1080, 1360, '#22d3ee')))
        + '<path d="M400 640V250Q700 130 1000 250V640Z" fill="#120b2c"/><path d="M400 250Q700 130 1000 250V286Q700 166 400 286Z" fill="#22b8cf"/><rect x="450" y="330" width="500" height="220" rx="12" fill="#f6b04b"/><circle cx="700" cy="440" r="80" fill="#ffe3a3"/>' + ''.join(person(x, 640, 96, '#120b2c', a) for x, a in ((610, False), (700, True), (790, False)))
        + '<path d="M0 170Q350 260 700 150T1400 170" stroke="#ffe3a3" stroke-width="4" fill="none"/>' + ''.join(f'<circle cx="{x}" cy="{lamp(x):.0f}" r="8" fill="#ffe3a3"/>' for x in range(50, 1400, 100)) + '<rect y="636" width="1400" height="170" fill="#0c0720"/>' + ''.join(person(x, 822, h, '#0c0720' if i % 3 else '#2a1750', i % 2 == 0) for i, (x, h) in enumerate((40 + k * 84, 178 + (k * 37) % 50) for k in range(17))),
    'plane': sky((0, '#2f7fb5'), (.6, '#a9dcec'), (1, '#fde6c4')) + disc(230, 560, 70, '#fff3d2', .25) + cloud(80, 330, 1.2, o=.75) + cloud(980, 230, 1, o=.7) + cloud(560, 650, 1.6) + cloud(-60, 720, 1.9) + cloud(1040, 700, 1.7)
        + '<path d="M0 560Q360 560 560 470" stroke="#fff" stroke-width="7" stroke-dasharray="6 26" stroke-linecap="round" fill="none"/><g transform="translate(790 390) rotate(-16)"><path d="M-20 0L-150-190H-90L110-6ZM-30 26L-170 200H-104L120 40Z" fill="#cfdbe6"/><path d="M-250-34H190Q290-28 306 6Q290 44 190 50H-190Q-240 40-250-34Z" fill="#fff"/><path d="M-250-30L-300-140H-240L-170-34Z" fill="#22b8cf"/><path d="M-252 12Q-240 50-190 50H190Q290 44 306 10Z" fill="#22b8cf" opacity=".28"/><path d="M226-18Q270-12 286 0H226Z" fill="#0a1b2e"/>' + ''.join(f'<circle cx="{x}" cy="-2" r="9" fill="#0e7490"/>' for x in range(-150, 200, 34)) + '</g>',
    'table': '<rect width="1400" height="800" fill="#e8c48f"/>' + ''.join(f'<rect y="{y}" width="1400" height="3" fill="#cfa468"/>' for y in range(100, 800, 133))
        + '<g transform="translate(700 420) rotate(-5)"><rect x="-430" y="-270" width="860" height="540" rx="10" fill="#fdf6e3"/><path d="M-430-60Q-250-170-90-60T200-130T430-30V270H-430Z" fill="#bfe3c4"/><path d="M-430 90Q-200 20-20 120T430 90V270H-430Z" fill="#9ed8e6"/>' + ''.join(f'<path d="M{x}-270V270" stroke="#0a1b2e" opacity=".12" stroke-width="3"/>' for x in (-215, 0, 215)) + '<path d="M-300 130Q-190-150-40-20T300-140" stroke="#e4576b" stroke-width="9" stroke-dasharray="24 18" fill="none" stroke-linecap="round"/>' + ''.join(f'<path d="M{x} {y}c-46-56-34-104 0-104s46 48 0 104Z" fill="{c}"/><circle cx="{x}" cy="{y - 66}" r="13" fill="#fff"/>' for x, y, c in ((-300, 130, '#0e7490'), (-40, -20, '#f0883e'), (300, -140, '#e4576b'))) + '</g>'
        + '<g transform="translate(170 180)"><circle r="96" fill="#fff"/><circle r="72" fill="#6b3f22"/><path d="M90-26q62 0 62 34t-66 32" stroke="#fff" stroke-width="20" fill="none"/></g><g transform="translate(1210 640) rotate(12)"><rect x="-84" y="-150" width="168" height="300" rx="26" fill="#0a1b2e"/><rect x="-72" y="-134" width="144" height="268" rx="16" fill="#ecfeff"/><rect x="-54" y="-104" width="84" height="32" rx="14" fill="#22d3ee"/><rect x="-26" y="-60" width="80" height="32" rx="14" fill="#cbd5e1"/><rect x="-54" y="-16" width="96" height="32" rx="14" fill="#22d3ee"/></g><g transform="translate(210 650) rotate(-24)"><rect x="-190" y="-13" width="330" height="26" rx="6" fill="#0e7490"/><path d="M140-13l52 13-52 13Z" fill="#fdf6e3"/><rect x="-206" y="-13" width="34" height="26" rx="8" fill="#e4576b"/></g><g transform="translate(1190 160) rotate(10)"><rect x="-110" y="-80" width="220" height="160" rx="14" fill="#123a5c"/><circle cy="-10" r="34" fill="none" stroke="#ffd166" stroke-width="7"/><rect x="-50" y="44" width="100" height="10" rx="5" fill="#ffd166"/></g>',
    'beach': sky((0, '#49b6d9'), (.7, '#d8f3f0'), (1, '#d8f3f0')) + disc(980, 150, 58, '#fff4cc', .28) + cloud(420, 130, .8) + '<path d="M900 430Q1080 320 1290 430Z" fill="#4c9a8a"/><rect y="426" width="1400" height="200" fill="#1ba0b8"/>' + waves(446, '#d8f7f8', .6, 4, 8) + '<path d="M0 590Q360 520 760 600T1400 560V800H0Z" fill="#d8f7f8"/><path d="M0 616Q360 546 760 626T1400 586V800H0Z" fill="#f6dba6"/>'
        + palm(170, 720, 430, 130, '#2c6e5a') + palm(80, 760, 330, -10, '#245c4b') + '<g transform="translate(890 640)"><path d="M0 90V-120" stroke="#fff" stroke-width="11"/><path d="M-170-90Q0-250 170-90Z" fill="#e4576b"/><path d="M-60-90Q0-250 60-90Z" fill="#fff"/></g>' + ''.join(f'<g transform="translate({x} {y}) skewX(-24)"><rect width="170" height="54" rx="9" fill="{c}"/><rect y="20" width="170" height="13" fill="#fff" opacity=".7"/></g>' for x, y, c in ((690, 706, '#22b8cf'), (930, 716, '#f6b04b'))) + person(560, 706, 116, '#0a1b2e') + person(620, 712, 108, '#8a3b4c', True),
    'dunes': sky((0, '#e8875a'), (1, '#fbe0ab')) + disc(420, 300, 84, '#fff1cf', .22) + hill(500, 70, '#e3a35f') + '<path d="M0 640Q380 430 760 620T1400 520V800H0Z" fill="#d18744"/><path d="M0 640Q380 430 760 620Q420 560 0 800Z" fill="#b86f35"/><path d="M300 800Q900 560 1400 700V800Z" fill="#a85f2d"/>'
        + ''.join(person(x, y, h, '#3b1f1a') for x, y, h in ((700, 604, 76), (770, 624, 80), (840, 638, 74), (910, 646, 82))),
}


def draw(name):
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t); page = t / 'p.html'; png = t / 'p.png'
        page.write_text(f'<style>*{{margin:0}}svg{{display:block}}</style><svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{SCENES[name]}</svg>')
        subprocess.run([CHROME, '--headless=new', '--disable-gpu', '--hide-scrollbars', f'--user-data-dir={t}/profile', f'--window-size={W},{H}', f'--screenshot={png}', page.as_uri()], check=True, capture_output=True, timeout=40)
        for size, quality, to in ((1400, 72, IMG), (560, 60, IMG / 'small')):
            subprocess.run(['sips', '-Z', str(size), '-s', 'format', 'jpeg', '-s', 'formatOptions', str(quality), str(png), '--out', str(to / f'{name}.jpg')], check=True, capture_output=True)


if __name__ == '__main__':
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(draw, sys.argv[1:] or SCENES))
