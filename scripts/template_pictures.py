"""Makes the small pictures of the template files, in docs/img/files/. Mac only, by hand, after the files change: python3 scripts/template_pictures.py"""
import pathlib, struct, subprocess, sys, tempfile, zlib

DOCS = pathlib.Path(__file__).resolve().parent.parent / 'docs'
OUT = DOCS / 'img' / 'files'
# file: how much of the page's height to keep at most, as a share of its width
WANT = {'group-trip-itinerary-template.xlsx': .62, 'group-trip-budget-template.xlsx': .75, 'trip-expense-spreadsheet.xlsx': .34, 'trip-planning-checklist.xlsx': .7, 'group-trip-packing-list.xlsx': .7, 'bachelorette-trip-budget.xlsx': .7,
        'ski-trip-budget.xlsx': .75, 'road-trip-planner.xlsx': .6, 'group-trip-agreement-template.pdf': 1.1, 'solo-travel-packing-list.pdf': 1.25, 'road-trip-bingo.pdf': 1.15, 'hiking-permit-dates-2027.pdf': 1.0, 'group-trip-meal-planner.xlsx': .62, 'group-trip-payment-tracker.xlsx': .6, 'family-reunion-budget.xlsx': .75, 'bachelor-party-budget.xlsx': .7}

def rows(png):
    """Each row of an 8-bit PNG, as raw bytes, and the bytes in one dot."""
    d = png.read_bytes(); at, data = 8, b''
    while at < len(d):
        n, kind = struct.unpack('>I4s', d[at:at + 8]); part = d[at + 8:at + 8 + n]; at += n + 12
        if kind == b'IHDR': w, h, bits, color = struct.unpack('>IIBB', part[:10]); assert bits == 8
        if kind == b'IDAT': data += part
    b = {0: 1, 2: 3, 4: 2, 6: 4}[color]; raw = zlib.decompress(data); size = w * b; old = bytearray(size); out = []
    for y in range(h):
        f = raw[y * (size + 1)]; r = bytearray(raw[y * (size + 1) + 1:(y + 1) * (size + 1)])
        for i in range(size):
            l = r[i - b] if i >= b else 0; u = old[i]; c = old[i - b] if i >= b else 0
            if f == 1: r[i] = (r[i] + l) & 255
            elif f == 2: r[i] = (r[i] + u) & 255
            elif f == 3: r[i] = (r[i] + (l + u) // 2) & 255
            elif f == 4:
                p = l + u - c; a, e, g = abs(p - l), abs(p - u), abs(p - c); r[i] = (r[i] + (l if a <= e and a <= g else u if e <= g else c)) & 255
        out.append(bytes(r)); old = r
    return w, h, b, out

if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    for name, most in [w for w in WANT.items() if len(sys.argv) < 2 or w[0] in sys.argv]:
        src = DOCS / 'files' / name
        with tempfile.TemporaryDirectory() as t:
            t = pathlib.Path(t); big = t / 'big.png'
            if name.endswith('pdf'): subprocess.run(['sips', '-s', 'format', 'png', '--resampleWidth', '1000', src, '--out', big], check=True, capture_output=True)
            else: subprocess.run(['qlmanage', '-t', '-s', '1000', '-o', t, src], check=True, capture_output=True, timeout=40); (t / f'{name}.png').rename(big)
            w, h, b, r = rows(big); blank = b'\xff' * (w * b)
            last = max(y for y in range(h) if r[y] != blank); high = min(last + 18, int(w * most), h)
            to = OUT / (src.stem + '.jpg')
            subprocess.run(['sips', '-c', str(high), str(w), '--cropOffset', '1', '0', big], check=True, capture_output=True)
            subprocess.run(['sips', '-s', 'format', 'jpeg', '-s', 'formatOptions', '60', '--resampleWidth', '900', big, '--out', to], check=True, capture_output=True)
        print(to.name, to.stat().st_size // 1024, 'KB')
