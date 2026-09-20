"""
Adds sky above the sign-in photograph.

    python3 scripts/extend-hero-sky.py in.png out.png <rows> <r,g,b>

The design shows the feature row sitting on open sky above the travelers,
with that sky darkening into the page's blue. The source crop has about 40pt
of sky above the mountains, which is not enough, so this grows it: each new
row is the photo's own (blurred) top edge blended toward the page colour,
more so the further up it goes. It reads as haze meeting the night — which
is what the design's sky does — rather than as a pasted-on gradient, because
the cloud colour and its horizontal variation come from the photograph.
Pure standard library; this machine has no Pillow.
"""
import struct, sys, zlib

def read_png(path):
    data = open(path, 'rb').read(); pos = 8; idat = b''; w = h = ct = 0
    while pos < len(data):
        ln = struct.unpack('>I', data[pos:pos+4])[0]; typ = data[pos+4:pos+8]; body = data[pos+8:pos+8+ln]
        if typ == b'IHDR': w, h, _bd, ct = struct.unpack('>IIBB', body[:10])
        elif typ == b'IDAT': idat += body
        pos += 12 + ln
    bpp = {6: 4, 2: 3}[ct]; stride = w * bpp
    raw = zlib.decompress(idat); rows = []; prev = bytearray(stride); i = 0
    for _ in range(h):
        f = raw[i]; i += 1; cur = bytearray(raw[i:i+stride]); i += stride
        for j in range(stride):
            a = cur[j-bpp] if j >= bpp else 0; b = prev[j]; c = prev[j-bpp] if j >= bpp else 0
            if f == 1: cur[j] = (cur[j] + a) & 255
            elif f == 2: cur[j] = (cur[j] + b) & 255
            elif f == 3: cur[j] = (cur[j] + (a + b) // 2) & 255
            elif f == 4:
                p = a + b - c; pa, pb, pc = abs(p-a), abs(p-b), abs(p-c)
                cur[j] = (cur[j] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        rows.append(bytes(cur)); prev = cur
    return w, h, bpp, rows

def write_png(path, w, h, rgb_rows):
    def chunk(t, b): return struct.pack('>I', len(b)) + t + b + struct.pack('>I', zlib.crc32(t + b) & 0xffffffff)
    body = b''.join(b'\x00' + r for r in rgb_rows)
    png = b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0))
    png += chunk(b'IDAT', zlib.compress(body, 9)) + chunk(b'IEND', b'')
    open(path, 'wb').write(png)

src, dst, extra = sys.argv[1], sys.argv[2], int(sys.argv[3])
page = tuple(int(v) for v in sys.argv[4].split(','))
w, h, bpp, rows = read_png(src)

# The photo's top edge: average of its first rows, then a wide horizontal
# blur, then pulled toward the band's overall mean. A narrower blur extruded
# the cloud band's brightness variation straight upward as vertical streaks;
# the mean keeps the extension a haze rather than a barcode.
TOP, RADIUS, LOCAL = 10, 70, 0.55
edge = [[0, 0, 0] for _ in range(w)]
for y in range(TOP):
    r = rows[y]
    for x in range(w):
        for c in range(3): edge[x][c] += r[x*bpp+c]
edge = [[v // TOP for v in px] for px in edge]
mean = [sum(px[c] for px in edge) // w for c in range(3)]
blurred = []
for x in range(w):
    lo, hi = max(0, x-RADIUS), min(w, x+RADIUS+1)
    n = hi - lo
    local = [sum(edge[i][c] for i in range(lo, hi)) // n for c in range(3)]
    blurred.append([int(local[c] * LOCAL + mean[c] * (1 - LOCAL)) for c in range(3)])

def smooth(t):  # ease so the seam at the photo is invisible
    return t * t * (3 - 2 * t)

ext = []
for i in range(extra):
    t = smooth(i / extra)            # 0 at the very top, 1 at the photo
    row = bytearray(w * 3)
    for x in range(w):
        for c in range(3):
            row[x*3+c] = int(page[c] * (1 - t) + blurred[x][c] * t)
    ext.append(bytes(row))

photo = [r if bpp == 3 else bytes(b for x in range(w) for b in r[x*4:x*4+3]) for r in rows]

# No hard join: the photo's own top rows are cross-faded from the extension's
# last row into the real clouds, so the seam is a gradient too.
SEAM = 48
last = ext[-1]
for y in range(SEAM):
    t = smooth((y + 1) / SEAM)   # 0 = extension, 1 = photograph
    src_row = photo[y]; row = bytearray(w * 3)
    for j in range(w * 3):
        row[j] = int(last[j] * (1 - t) + src_row[j] * t)
    photo[y] = bytes(row)

write_png(dst, w, h + extra, ext + photo)
print(f'{dst}: {w}x{h + extra} (+{extra} rows of sky)')
