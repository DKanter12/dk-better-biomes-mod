import types, os, struct, zlib

src = open('tools/gen_textures_v3.py', encoding='utf-8').read()
g = types.ModuleType('g')
g.__file__ = os.path.abspath('tools/gen_textures_v3.py')
exec(compile(src[:src.index('if __name__')], 'g', 'exec'), g.__dict__)
read_png = g.read_png


def write_png_fast(path, w, h, px):
    raw = bytearray()
    fmt = "%dB" % (1 + 4 * w)
    for y in range(h):
        row = px[y]
        flat = [0]
        for p in row:
            flat.append(p[0])
            flat.append(p[1])
            flat.append(p[2])
            flat.append(p[3])
        raw += struct.pack(fmt, *flat)
    comp = zlib.compress(bytes(raw), 6)

    def chunk(tag, payload):
        c = struct.pack(">I", len(payload)) + tag + payload
        return c + struct.pack(">I", zlib.crc32(tag + payload) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)
    with open(path, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", comp) + chunk(b"IEND", b""))


imgs = [read_png('tools/sheets/sheet_%d.png' % i) for i in range(1, 6)]
w = max(im[0] for im in imgs)
h = sum(im[1] for im in imgs) + 5 * 10
bg = [(230, 230, 230, 255)] * w
out = [bg[:] for _ in range(h)]
y = 0
for (iw, ih, px) in imgs:
    for r in range(ih):
        out[y + r][0:iw] = px[r]
    y += ih + 10
write_png_fast('tools/sheets/all.png', w, h, out)
print('all.png', w, 'x', h)
