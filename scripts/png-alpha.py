"""
Turns a white-on-black PNG into white-on-transparent, with luminance as alpha.

    python3 scripts/png-alpha.py in.png out.png [max_width]

Pure standard library, because the machine that builds assets has no Pillow.
"""
import struct, sys, zlib

def read_png(path):
    data = open(path, 'rb').read(); pos = 8; idat = b''; w = h = ct = 0
    while pos < len(data):
        ln = struct.unpack('>I', data[pos:pos+4])[0]; typ = data[pos+4:pos+8]; body = data[pos+8:pos+8+ln]
        if typ == b'IHDR': w, h, _bd, ct = struct.unpack('>IIBB', body[:10])
        elif typ == b'IDAT': idat += body
        pos += 12 + ln
    bpp = {6: 4, 2: 3, 0: 1, 4: 2}[ct]; stride = w * bpp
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

def write_png(path, w, h, rgba_rows):
    def chunk(t, b): return struct.pack('>I', len(b)) + t + b + struct.pack('>I', zlib.crc32(t + b) & 0xffffffff)
    body = b''.join(b'\x00' + r for r in rgba_rows)
    png = b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 6, 0, 0, 0))
    png += chunk(b'IDAT', zlib.compress(body, 9)) + chunk(b'IEND', b'')
    open(path, 'wb').write(png)

src, dst = sys.argv[1], sys.argv[2]
max_w = int(sys.argv[3]) if len(sys.argv) > 3 else None
w, h, bpp, rows = read_png(src)
step = 1
if max_w and w > max_w:
    step = -(-w // max_w)          # integer downsample; the source is oversampled anyway
out_w, out_h = w // step, h // step
out = []
for y in range(out_h):
    row = rows[y * step]; o = bytearray(out_w * 4)
    for x in range(out_w):
        px = row[x * step * bpp:(x * step + 1) * bpp]
        lum = px[0] if bpp < 3 else (px[0] * 299 + px[1] * 587 + px[2] * 114) // 1000
        o[x*4:x*4+4] = bytes((255, 255, 255, lum))
    out.append(bytes(o))
write_png(dst, out_w, out_h, out)
print(f'{dst}: {out_w}x{out_h}')
