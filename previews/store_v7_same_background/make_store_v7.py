"""Store image preview v7: same see-through background and the same dark PRO EDITION strip on all three.

Writes previews only (this folder); the mod's store_*.dds files are not touched.
- Flatbed: its flat gray background (165,162,165 outer, 173,170,165 inner panel) is cut away by flood fill
  from the image edge, so gray parts of the truck itself stay. Truck position unchanged.
- Box Truck: rows 436-511 (red/yellow banner) replaced by the dark strip the Flatbed and Dump use.
- Dump Truck: unchanged (already see-through with the dark strip).
"""
from pathlib import Path
from PIL import Image, ImageDraw

R = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
BANNER_TOP = 436

# Inputs are the shop images as they were before v7 (kept in this folder, so a re-run after --install is the same).
SRC = OUT / 'originals'
if not SRC.exists():
    SRC.mkdir()
    for n in ('store_flatbedTruck', 'store_boxTruck', 'store_dumpTruck'):
        (SRC / f'{n}.dds').write_bytes((R / f'{n}.dds').read_bytes())
flat = Image.open(SRC / 'store_flatbedTruck.dds').convert('RGBA')
box = Image.open(SRC / 'store_boxTruck.dds').convert('RGBA')
strip = flat.crop((0, BANNER_TOP, 512, 512))

# Flatbed: mark background-colored pixels, keep only those connected to the edge.
BG = [(165, 162, 165), (173, 170, 165)]
TOL = 6
rgb = flat.convert('RGB')
key = Image.new('L', rgb.size, 0)
kp, rp = key.load(), rgb.load()
for y in range(BANNER_TOP):
    for x in range(512):
        p = rp[x, y]
        if any(max(abs(p[i] - c[i]) for i in range(3)) <= TOL for c in BG):
            kp[x, y] = 255
for seed in [(0, 0), (511, 0), (0, BANNER_TOP - 1), (511, BANNER_TOP - 1)]:
    ImageDraw.floodfill(key, seed, 128, thresh=0)
# Closed see-through gaps (headboard grid, behind the bumper, under the deck): background pockets of
# 40+ pixels. The cab glass pocket (x < 60) is left alone.
seen = set()
for y in range(BANNER_TOP):
    for x in range(512):
        if kp[x, y] != 255 or (x, y) in seen:
            continue
        stack, pts = [(x, y)], []
        seen.add((x, y))
        while stack:
            a, b = stack.pop()
            pts.append((a, b))
            for u, v in ((a + 1, b), (a - 1, b), (a, b + 1), (a, b - 1)):
                if 0 <= u < 512 and 0 <= v < BANNER_TOP and kp[u, v] == 255 and (u, v) not in seen:
                    seen.add((u, v))
                    stack.append((u, v))
        if len(pts) >= 40 and min(q[0] for q in pts) >= 60:
            for q in pts:
                kp[q] = 128
alpha = flat.getchannel('A').copy()
ap = alpha.load()
for y in range(BANNER_TOP):
    for x in range(512):
        if kp[x, y] == 128:
            ap[x, y] = 0
# Edge pixels are blended with the old gray. In a band along the outline, key them: alpha from the
# distance to the nearest background gray, and the gray taken back out of their color.
from PIL import ImageFilter
flat.putalpha(alpha)
BAND = 4
SOFT = 45.0
hole = Image.new('L', (512, 512), 0)
hp = hole.load()
for y in range(BANNER_TOP):
    for x in range(512):
        if ap[x, y] == 0:
            hp[x, y] = 255
band = hole.filter(ImageFilter.MaxFilter(2 * BAND + 1)).load()
fp = flat.load()
for y in range(BANNER_TOP):
    for x in range(512):
        if ap[x, y] == 0 or band[x, y] == 0:
            continue
        p = rp[x, y]
        c = min(BG, key=lambda c: sum(abs(p[i] - c[i]) for i in range(3)))
        d = max(abs(p[i] - c[i]) for i in range(3))
        a = min(1.0, d / SOFT)
        if a < 1.0:
            if a <= 0.05:
                fp[x, y] = (0, 0, 0, 0)
            else:
                col = tuple(max(0, min(255, round(c[i] + (p[i] - c[i]) / a))) for i in range(3))
                fp[x, y] = col + (round(255 * a),)
alpha = flat.getchannel('A')
flat.putalpha(alpha)
flat_new = flat

# Dump: re-cut from the same render the current image came from (previews/dump_v10_full_taper/01_small_front.png),
# same crop/size/placement as source/dump_runtime/make_store_image.py. The old cut kept the glow around the fuel
# tank (gray bubble) and punched holes where wall pixels matched the gray. Here only NEUTRAL gray (r=g=b within 3,
# brightness 150-225: background gradient + tank glow) connected to the outside is removed; the bucket walls are
# slightly blue, so they stay.
src = Image.open(R / 'previews/dump_v10_full_taper/01_small_front.png').convert('RGB')
src = src.crop((8, 8, src.width - 8, src.height - 45))
W, H = src.size
sp = src.load()
def is_bg(p):
    return max(p) - min(p) <= 3 and 150 <= p[0] <= 225
mark = Image.new('L', (W, H), 0)
mp = mark.load()
for y in range(H):
    for x in range(W):
        if is_bg(sp[x, y]):
            mp[x, y] = 255
for seed in [(0, 0), (W - 1, 0), (0, H - 1), (W - 1, H - 1)]:
    ImageDraw.floodfill(mark, seed, 128, thresh=0)
dsrc = src.convert('RGBA')
dp = dsrc.load()
for y in range(H):
    for x in range(W):
        if mp[x, y] == 128:
            dp[x, y] = (0, 0, 0, 0)
# soft edge: in a 3 px band around the cut, neutral light pixels fade by their distance from the gray
from PIL import ImageFilter as _F
holes = mark.point(lambda v: 255 if v == 128 else 0).filter(_F.MaxFilter(7)).load()
for y in range(H):
    for x in range(W):
        if mp[x, y] == 128 or holes[x, y] == 0:
            continue
        p = sp[x, y]
        d = max(abs(p[i] - 171) for i in range(3))
        a = min(1.0, d / 45.0)
        if a < 1.0:
            if a <= 0.05:
                dp[x, y] = (0, 0, 0, 0)
            else:
                dp[x, y] = tuple(max(0, min(255, round(171 + (p[i] - 171) / a))) for i in range(3)) + (round(255 * a),)
dsrc = dsrc.crop(dsrc.getchannel('A').getbbox())
dsrc.thumbnail((470, 402), Image.Resampling.LANCZOS)
dump = Image.new('RGBA', (512, 512), (0, 0, 0, 0))
dump.alpha_composite(dsrc, ((512 - dsrc.width) // 2, 428 - dsrc.height))
dump.paste(strip, (0, BANNER_TOP))

box_new = box.copy()
box_new.paste(strip, (0, BANNER_TOP))

import sys
for name, im in [('store_boxTruck', box_new), ('store_flatbedTruck', flat_new), ('store_dumpTruck', dump)]:
    im.save(OUT / f'{name}_v7.png')
    if '--install' in sys.argv:
        # approved by the user 2026-12-12: all three as 512x512 DXT5 (real alpha), no mipmaps
        im.save(R / f'{name}.dds', pixel_format='DXT5')
        print('installed', f'{name}.dds')

# Side-by-side views: on a checkerboard (shows what is see-through) and on the shop's dark tile color.
def sheet(bgfn, path):
    c = Image.new('RGB', (512 * 3 + 40, 512), (40, 40, 40))
    for i, im in enumerate([box_new, flat_new, dump]):
        bg = bgfn()
        bg.alpha_composite(im)
        c.paste(bg.convert('RGB'), (i * 532, 0))
    c.save(path)

def checker():
    b = Image.new('RGBA', (512, 512), (200, 200, 200, 255))
    d = ImageDraw.Draw(b)
    for y in range(0, 512, 32):
        for x in range(0, 512, 32):
            if (x // 32 + y // 32) % 2:
                d.rectangle((x, y, x + 31, y + 31), fill=(150, 150, 150, 255))
    return b

sheet(checker, OUT / 'compare_checker.png')
sheet(lambda: Image.new('RGBA', (512, 512), (30, 36, 44, 255)), OUT / 'compare_dark.png')
print('written to', OUT)
