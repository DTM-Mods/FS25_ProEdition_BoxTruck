"""Dump body decal sheet (preview v17): ANSI-style safety labels, data plate, tailgate lettering, conspicuity tape.
Everything is drawn here (fonts: Windows Arial Bold / Bahnschrift). python -I make_decals.py <outdir>
Writes dumpDecals_diffuse.png (2048x2048 RGBA) and regions.json (pixel boxes; the placement script maps UVs from it)."""
import json, math, os, random, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = sys.argv[1]
W = 2048
S = 4                       # supersampling
F = 'C:/Windows/Fonts/'
img = Image.new('RGBA', (W * S, W * S), (0, 0, 0, 0))
d = ImageDraw.Draw(img)
REG = {}

RED = (200, 16, 46, 255); ORANGE = (255, 121, 0, 255); YELLOW = (255, 205, 0, 255); BLUE = (0, 75, 160, 255)
BLACK = (18, 18, 18, 255); WHITE = (250, 250, 248, 255); STEEL = (196, 200, 204, 255)


def font(name, px):
    return ImageFont.truetype(F + name, int(px * S))


def box(name, x0, y0, x1, y1):
    REG[name] = [x0, y0, x1, y1]
    return x0 * S, y0 * S, x1 * S, y1 * S


def rr(b, r, fill, outline=None, width=0):
    d.rounded_rectangle(b, radius=r * S, fill=fill, outline=outline, width=int(width * S))


def text_fit(b, lines, fname, maxpx, fill, align='left', spacing=1.12, bold_first=False):
    """lines into box b (supersampled coords), largest size <= maxpx that fits."""
    x0, y0, x1, y1 = b
    px = maxpx
    while px > 8:
        f = font(fname, px)
        hs = [f.getbbox(l)[3] - f.getbbox('A')[1] for l in lines]
        ws = [f.getlength(l) for l in lines]
        th = px * S * spacing * (len(lines) - 1) + px * S
        if max(ws) <= (x1 - x0) and th <= (y1 - y0):
            break
        px -= 1
    y = y0 + ((y1 - y0) - th) / 2
    for l in lines:
        w = f.getlength(l)
        x = x0 if align == 'left' else x0 + ((x1 - x0) - w) / 2
        d.text((x, y), l, font=f, fill=fill)
        y += px * S * spacing


def alert_triangle(cx, cy, size, fg, bg):
    """ANSI safety alert symbol: triangle with exclamation mark (size = height, supersampled)."""
    h = size; w = h * 1.15
    d.polygon([(cx, cy - h / 2), (cx + w / 2, cy + h / 2), (cx - w / 2, cy + h / 2)], fill=fg)
    i = h * 0.2
    d.polygon([(cx, cy - h / 2 + i * 1.25), (cx + w / 2 - i * 0.95, cy + h / 2 - i * 0.55), (cx - w / 2 + i * 0.95, cy + h / 2 - i * 0.55)], fill=bg)
    bw = h * 0.085
    d.rounded_rectangle((cx - bw / 2, cy - h * 0.12, cx + bw / 2, cy + h * 0.2), radius=bw / 2, fill=fg)
    d.ellipse((cx - bw * 0.6, cy + h * 0.25, cx + bw * 0.6, cy + h * 0.25 + bw * 1.2), fill=fg)


def limb(pts, w, fill=BLACK):
    d.line(pts, fill=fill, width=int(w), joint='curve')
    for p in (pts[0], pts[-1]):
        d.ellipse((p[0] - w / 2, p[1] - w / 2, p[0] + w / 2, p[1] + w / 2), fill=fill)


def figure(x, y, s, pose='stand'):
    """ISO-style person; (x,y) = feet centre, s = height (supersampled)."""
    w = s * 0.11
    head = (x + (s * 0.12 if pose == 'crouch' else 0), y - s * (0.78 if pose == 'crouch' else 0.92))
    r = s * 0.075
    d.ellipse((head[0] - r, head[1] - r, head[0] + r, head[1] + r), fill=BLACK)
    if pose == 'stand':
        neck = (x, y - s * 0.8); hip = (x, y - s * 0.42)
        limb([neck, hip], w * 1.25)
        limb([hip, (x - s * 0.12, y)], w); limb([hip, (x + s * 0.12, y)], w)
        limb([(x, y - s * 0.74), (x - s * 0.17, y - s * 0.45)], w * 0.9); limb([(x, y - s * 0.74), (x + s * 0.17, y - s * 0.45)], w * 0.9)
    elif pose == 'run':
        neck = (x + s * 0.06, y - s * 0.8); hip = (x - s * 0.02, y - s * 0.42)
        limb([neck, hip], w * 1.25)
        limb([hip, (x + s * 0.14, y - s * 0.22), (x + s * 0.1, y)], w); limb([hip, (x - s * 0.12, y - s * 0.2), (x - s * 0.26, y - s * 0.1)], w)
        limb([(x + s * 0.05, y - s * 0.72), (x + s * 0.22, y - s * 0.55)], w * 0.9); limb([(x + s * 0.05, y - s * 0.72), (x - s * 0.12, y - s * 0.6), (x - s * 0.2, y - s * 0.7)], w * 0.9)
    else:  # crouch (working under something)
        neck = (x + s * 0.08, y - s * 0.66); hip = (x - s * 0.12, y - s * 0.34)
        limb([neck, hip], w * 1.25)
        limb([hip, (x, y - s * 0.18), (x - s * 0.04, y)], w); limb([hip, (x - s * 0.26, y - s * 0.14), (x - s * 0.3, y)], w)
        limb([(x + s * 0.06, y - s * 0.6), (x + s * 0.28, y - s * 0.62)], w * 0.9)


def dump_truck(x, y, s, tilt, fill=BLACK):
    """side view of a truck with a tipped body; (x,y) = rear wheel ground point, s = length (supersampled)."""
    wr = s * 0.09
    # chassis + cab (cab on the right)
    d.rectangle((x - s * 0.35, y - wr * 2.2, x + s * 0.55, y - wr * 1.55), fill=fill)
    d.polygon([(x + s * 0.42, y - wr * 1.6), (x + s * 0.42, y - s * 0.42), (x + s * 0.58, y - s * 0.42), (x + s * 0.66, y - s * 0.2), (x + s * 0.66, y - wr * 1.6)], fill=fill)
    d.polygon([(x + s * 0.47, y - s * 0.37), (x + s * 0.57, y - s * 0.37), (x + s * 0.62, y - s * 0.22), (x + s * 0.47, y - s * 0.22)], fill=WHITE)
    for wx in (x - s * 0.2, x, x + s * 0.52):
        d.ellipse((wx - wr, y - wr * 2, wx + wr, y), fill=fill)
        d.ellipse((wx - wr * 0.4, y - wr * 1.4, wx + wr * 0.4, y - wr * 0.6), fill=WHITE)
    # body hinged at the rear end of the chassis
    hx, hy = x - s * 0.36, y - wr * 2.3
    a = math.radians(tilt)
    L, H = s * 0.74, s * 0.22
    def p(u, v):
        return (hx + u * math.cos(a) + v * math.sin(a), hy - u * math.sin(a) + v * math.cos(a))
    d.polygon([p(0, 0), p(L, 0), p(L, -H), p(0, -H)], fill=fill)
    return p


def label(name, x0, y0, x1, y1, word, colour, word_fill, lines, picto):
    b = box(name, x0, y0, x1, y1)
    X0, Y0, X1, Y1 = b
    rr(b, 14, BLACK)
    inner = (X0 + 6 * S, Y0 + 6 * S, X1 - 6 * S, Y1 - 6 * S)
    rr(inner, 10, WHITE)
    hh = (Y1 - Y0) * 0.24
    head = (X0 + 6 * S, Y0 + 6 * S, X1 - 6 * S, Y0 + 6 * S + hh)
    rr(head, 10, colour); d.rectangle((head[0], head[3] - 12 * S, head[2], head[3]), fill=colour)
    if word == 'DANGER':  # ANSI: white word on red, inside a black-outlined oval band
        ov = (head[0] + hh * 0.9, head[1] + hh * 0.12, head[2] - hh * 0.9, head[3] - hh * 0.12)
        d.rounded_rectangle(ov, radius=(ov[3] - ov[1]) / 2, fill=colour, outline=WHITE, width=int(4 * S))
    f = font('arialbd.ttf', hh / S * 0.66)
    tw = f.getlength(word); tri = hh * 0.62
    gx = (head[0] + head[2]) / 2 - (tw + tri * 1.35) / 2
    alert_triangle(gx + tri * 0.55, (head[1] + head[3]) / 2, tri, word_fill, colour)
    d.text((gx + tri * 1.35, (head[1] + head[3]) / 2), word, font=f, fill=word_fill, anchor='lm')
    # pictogram panel (left) and message (right)
    pw = (Y1 - head[3]) - 14 * S
    pb = (X0 + 14 * S, head[3] + 8 * S, X0 + 14 * S + pw, Y1 - 14 * S)
    d.rectangle(pb, fill=WHITE, outline=BLACK, width=int(5 * S))
    picto(pb)
    tb = (pb[2] + 22 * S, head[3] + 12 * S, X1 - 22 * S, Y1 - 18 * S)
    f1 = lines[0]
    hb = (tb[0], tb[1], tb[2], tb[1] + (tb[3] - tb[1]) * 0.3)
    text_fit(hb, [f1], 'arialbd.ttf', 60, BLACK)
    text_fit((tb[0], hb[3] + 6 * S, tb[2], tb[3]), lines[1:], 'arial.ttf' if os.path.exists(F + 'arial.ttf') else 'arialbd.ttf', 40, BLACK, spacing=1.2)


def picto_crush(b):
    x0, y0, x1, y1 = b; s = x1 - x0
    gy = y1 - s * 0.1
    d.line((x0 + s * 0.05, gy, x1 - s * 0.05, gy), fill=BLACK, width=int(4 * S))
    st = s * 0.66
    dump_truck(x0 + s * 0.5, gy, st, 42)
    # person crouching on the chassis, under the raised body
    figure(x0 + s * 0.5 - st * 0.02, gy - st * 0.09 * 2.2, s * 0.2, 'crouch')
    # falling arrow above the body
    ax, ay = x0 + s * 0.6, y0 + s * 0.04
    d.polygon([(ax - s * 0.05, ay), (ax + s * 0.05, ay), (ax + s * 0.05, ay + s * 0.12), (ax + s * 0.1, ay + s * 0.12), (ax, ay + s * 0.22), (ax - s * 0.1, ay + s * 0.12), (ax - s * 0.05, ay + s * 0.12)], fill=RED)


def picto_power(b):
    x0, y0, x1, y1 = b; s = x1 - x0
    gy = y1 - s * 0.1
    d.line((x0 + s * 0.05, gy, x1 - s * 0.05, gy), fill=BLACK, width=int(4 * S))
    dump_truck(x0 + s * 0.62, gy, s * 0.6, 48)
    # power line on two poles at the top
    ly = y0 + s * 0.14
    d.line((x0 + s * 0.03, ly, x1 - s * 0.03, ly + s * 0.04), fill=BLACK, width=int(5 * S))
    d.line((x0 + s * 0.03, ly + s * 0.07, x1 - s * 0.03, ly + s * 0.11), fill=BLACK, width=int(5 * S))
    # lightning bolt between line and body
    bx, by = x0 + s * 0.3, ly + s * 0.08
    d.polygon([(bx, by), (bx + s * 0.1, by), (bx + s * 0.05, by + s * 0.12), (bx + s * 0.12, by + s * 0.12), (bx - s * 0.02, by + s * 0.3), (bx + s * 0.02, by + s * 0.16), (bx - s * 0.05, by + s * 0.16)], fill=RED)


def picto_clear(b):
    x0, y0, x1, y1 = b; s = x1 - x0
    gy = y1 - s * 0.1
    d.line((x0 + s * 0.05, gy, x1 - s * 0.05, gy), fill=BLACK, width=int(4 * S))
    dump_truck(x0 + s * 0.7, gy, s * 0.5, 40)
    figure(x0 + s * 0.2, gy, s * 0.36, 'run')
    ay = y0 + s * 0.2
    d.polygon([(x0 + s * 0.42, ay - s * 0.04), (x0 + s * 0.2, ay - s * 0.04), (x0 + s * 0.2, ay - s * 0.1), (x0 + s * 0.06, ay), (x0 + s * 0.2, ay + s * 0.1), (x0 + s * 0.2, ay + s * 0.04), (x0 + s * 0.42, ay + s * 0.04)], fill=BLACK)


def picto_lower(b):
    x0, y0, x1, y1 = b; s = x1 - x0
    gy = y1 - s * 0.12
    d.line((x0 + s * 0.05, gy, x1 - s * 0.05, gy), fill=BLACK, width=int(4 * S))
    dump_truck(x0 + s * 0.42, gy, s * 0.66, 0)
    # curved arrow: body down
    cx, cy, r = x0 + s * 0.34, y0 + s * 0.5, s * 0.17
    d.arc((cx - r, cy - r, cx + r, cy + r), 200, 300, fill=BLACK, width=int(9 * S))
    a = math.radians(200); tip = (cx + r * math.cos(a), cy + r * math.sin(a))
    d.polygon([(tip[0] - s * 0.07, tip[1] - s * 0.02), (tip[0] + s * 0.07, tip[1] - s * 0.02), (tip[0], tip[1] + s * 0.1)], fill=BLACK)
    # speed lines: driving
    for k in range(3):
        yy = gy - s * (0.12 + 0.07 * k)
        d.line((x1 - s * 0.16, yy, x1 - s * 0.04, yy), fill=BLACK, width=int(4 * S))


def picto_pinch(b):
    x0, y0, x1, y1 = b; s = x1 - x0
    # two plates closing on a hand
    d.rectangle((x0 + s * 0.1, y0 + s * 0.12, x0 + s * 0.9, y0 + s * 0.28), fill=BLACK)
    d.rectangle((x0 + s * 0.1, y1 - s * 0.28, x0 + s * 0.9, y1 - s * 0.12), fill=BLACK)
    hx, hy = x0 + s * 0.5, y0 + s * 0.5
    for i, dx in enumerate((-0.18, -0.06, 0.06, 0.18)):
        d.rounded_rectangle((hx + s * dx - s * 0.045, hy - s * 0.2 + abs(dx) * s * 0.4, hx + s * dx + s * 0.045, hy + s * 0.05), radius=s * 0.04, fill=BLACK)
    d.rounded_rectangle((hx - s * 0.24, hy - s * 0.02, hx + s * 0.24, hy + s * 0.2), radius=s * 0.06, fill=BLACK)
    for yy, dy in ((y0 + s * 0.34, 1), (y1 - s * 0.34, -1)):
        d.polygon([(x0 + s * 0.84, yy - dy * s * 0.02), (x0 + s * 0.94, yy - dy * s * 0.02), (x0 + s * 0.89, yy + dy * s * 0.06)], fill=RED)


# ---------- row 0/1: four big labels (1000 x 540 px; physical about 0.40 x 0.22 m) ----------
label('danger_crush', 8, 8, 1016, 540, 'DANGER', RED, WHITE,
      ['CRUSH HAZARD', 'A raised body can fall and kill.', 'Never go under a raised body', 'unless the body prop is in place.'], picto_crush)
label('warning_power', 1032, 8, 2040, 540, 'WARNING', ORANGE, BLACK,
      ['ELECTROCUTION HAZARD', 'Contact with power lines kills.', 'Check overhead clearance', 'before raising the body.'], picto_power)
label('warning_clear', 8, 556, 1016, 1088, 'WARNING', ORANGE, BLACK,
      ['STAY CLEAR WHEN DUMPING', 'Load can shift or fall suddenly.', 'Keep 15 ft (5 m) away', 'from a raising body.'], picto_clear)
label('caution_lower', 1032, 556, 2040, 1088, 'CAUTION', YELLOW, BLACK,
      ['LOWER BODY BEFORE DRIVING', 'Body must be fully down and', 'the PTO off before', 'the truck moves.'], picto_lower)

# ---------- row 2: pinch point, grease, data plate, notice ----------
b = box('caution_pinch', 8, 1104, 308, 1404)
X0, Y0, X1, Y1 = b
rr(b, 12, BLACK); rr((X0 + 5 * S, Y0 + 5 * S, X1 - 5 * S, Y1 - 5 * S), 9, YELLOW)
alert_triangle((X0 + X1) / 2, Y0 + 40 * S, 52 * S, BLACK, YELLOW)
picto_pinch((X0 + 70 * S, Y0 + 72 * S, X1 - 70 * S, Y0 + 232 * S))
text_fit((X0 + 16 * S, Y1 - 66 * S, X1 - 16 * S, Y1 - 14 * S), ['PINCH POINT', 'KEEP HANDS CLEAR'], 'arialbd.ttf', 26, BLACK, align='center', spacing=1.05)

b = box('grease', 324, 1104, 624, 1404)
X0, Y0, X1, Y1 = b
d.ellipse(b, fill=BLACK); d.ellipse((X0 + 8 * S, Y0 + 8 * S, X1 - 8 * S, Y1 - 8 * S), fill=YELLOW)
cx, cy = (X0 + X1) / 2, (Y0 + Y1) / 2 - 22 * S
# grease nipple symbol
d.rectangle((cx - 30 * S, cy + 10 * S, cx + 30 * S, cy + 36 * S), fill=BLACK)
d.rectangle((cx - 16 * S, cy - 20 * S, cx + 16 * S, cy + 12 * S), fill=BLACK)
d.ellipse((cx - 24 * S, cy - 58 * S, cx + 24 * S, cy - 12 * S), fill=BLACK)
text_fit((X0 + 40 * S, cy + 48 * S, X1 - 40 * S, cy + 118 * S), ['GREASE', 'WEEKLY'], 'arialbd.ttf', 34, BLACK, align='center', spacing=1.05)

b = box('data_plate', 640, 1104, 1140, 1404)
X0, Y0, X1, Y1 = b
rr(b, 18, (150, 154, 158, 255)); rr((X0 + 6 * S, Y0 + 6 * S, X1 - 6 * S, Y1 - 6 * S), 14, STEEL)
for rx, ry in ((X0 + 24 * S, Y0 + 24 * S), (X1 - 24 * S, Y0 + 24 * S), (X0 + 24 * S, Y1 - 24 * S), (X1 - 24 * S, Y1 - 24 * S)):
    d.ellipse((rx - 9 * S, ry - 9 * S, rx + 9 * S, ry + 9 * S), fill=(120, 124, 128, 255))
    d.ellipse((rx - 5 * S, ry - 5 * S, rx + 5 * S, ry + 5 * S), fill=(214, 218, 222, 255))
text_fit((X0 + 46 * S, Y0 + 26 * S, X1 - 46 * S, Y0 + 70 * S), ['PRO EDITION TRUCKS'], 'bahnschrift.ttf', 40, (40, 42, 46, 255), align='center')
d.line((X0 + 40 * S, Y0 + 78 * S, X1 - 40 * S, Y0 + 78 * S), fill=(60, 62, 66, 255), width=int(3 * S))
# DUMP-250: the serial number itself is one of the serial stickers below
rows = [('MODEL', 'PX-DB 8x4 TIPPER'), ('SERIAL NO.', ''), ('BODY', 'HARDOX 450 / ZINC'),
        ('HYD. CYL.', '5-STAGE  2,500 PSI'), ('TIP ANGLE', 'REAR 50\u00b0  SIDE 45\u00b0'), ('BUILT', '2025')]
fl = font('bahnschrift.ttf', 25)
for i, (k, v) in enumerate(rows):
    yy = Y0 + (98 + i * 32) * S
    d.text((X0 + 40 * S, yy), k, font=fl, fill=(55, 58, 62, 255))
    d.text((X0 + 210 * S, yy), v, font=fl, fill=(25, 27, 30, 255))

b = box('notice_capacity', 1156, 1104, 2040, 1404)
X0, Y0, X1, Y1 = b
rr(b, 14, BLACK); rr((X0 + 6 * S, Y0 + 6 * S, X1 - 6 * S, Y1 - 6 * S), 10, WHITE)
hh = 78 * S
d.rounded_rectangle((X0 + 6 * S, Y0 + 6 * S, X1 - 6 * S, Y0 + 6 * S + hh), radius=10 * S, fill=BLUE)
d.rectangle((X0 + 6 * S, Y0 + hh - 6 * S, X1 - 6 * S, Y0 + 6 * S + hh), fill=BLUE)
text_fit((X0 + 20 * S, Y0 + 14 * S, X1 - 20 * S, Y0 + hh), ['NOTICE'], 'arialbd.ttf', 56, WHITE, align='center')
text_fit((X0 + 30 * S, Y0 + hh + 20 * S, X1 - 30 * S, Y1 - 22 * S),
         ['Do not exceed rated capacity or gross vehicle weight.', 'Spread the load evenly. Close and lock all doors',
          'and the tailgate before loading. Never tip on a slope', 'or with the truck on soft ground.'], 'arialbd.ttf', 40, BLACK, align='center', spacing=1.22)

# ---------- row 3: tailgate lettering (black letters, thin white edge) ----------
b = box('tailgate_text', 0, 1420, 2048, 1716)
X0, Y0, X1, Y1 = b
def outlined(xy, s, f, anchor):
    d.text(xy, s, font=f, fill=BLACK, anchor=anchor, stroke_width=int(5 * S), stroke_fill=WHITE)
f1 = font('impact.ttf', 150); f2 = font('arialbd.ttf', 58)
outlined(((X0 + X1) / 2, Y0 + 100 * S), 'STAY BACK 200 FT', f1, 'mm')
outlined(((X0 + X1) / 2, Y0 + 238 * S), 'NOT RESPONSIBLE FOR BROKEN WINDSHIELDS', f2, 'mm')

# ---------- row 4: conspicuity tape, 7 in red / 11 in white, 2 in high (2048 px = 3 periods = 1.3716 m) ----------
b = box('tape', 0, 1732, 2048, 1812)
X0, Y0, X1, Y1 = b
per = (X1 - X0) / 3
for k in range(3):
    xa = X0 + k * per; xr = xa + per * 7 / 18
    d.rectangle((xa, Y0, xr, Y1), fill=(214, 20, 36, 255))
    d.rectangle((xr, Y0, xa + per, Y1), fill=(246, 246, 240, 255))
    # micro-prism diamond pattern
    step = 10 * S
    for xx in range(int(xa), int(xa + per), int(step)):
        d.line((xx, Y0, xx + step * 0.8, Y1), fill=(0, 0, 0, 22), width=S)
    ft = font('arialbd.ttf', 20)
    d.text((xr + (per * 11 / 18) / 2, (Y0 + Y1) / 2), 'DOT-C2', font=ft, fill=(150, 150, 150, 255), anchor='mm')
b = box('tape_white', 0, 1824, 1024, 1904)
d.rectangle(b, fill=(246, 246, 240, 255))
for xx in range(int(b[0]), int(b[2]), int(10 * S)):
    d.line((xx, b[1], xx + 8 * S, b[3]), fill=(0, 0, 0, 22), width=S)
d.text(((b[0] + b[2]) / 2, (b[1] + b[3]) / 2), 'DOT-C2', font=font('arialbd.ttf', 20), fill=(150, 150, 150, 255), anchor='mm')

# ---------- DUMP-250: ten serial-number stickers for the plate's serial line (same font, size and colour as the plate) ----------
rnd = random.Random(2025)
SERIALS = []
while len(SERIALS) < 10:
    sn = 'PX25-%04d-%s' % (rnd.randint(100, 9999), rnd.choice('ABCDEFGHJKLMNPRSTUVWXYZ'))
    if sn not in SERIALS:
        SERIALS.append(sn)
for i, sn in enumerate(SERIALS):
    col, row = i % 5, i // 5
    b = box('serial%d' % i, 8 + col * 290, 1920 + row * 44, 8 + col * 290 + 275, 1920 + row * 44 + 34)
    d.text((b[0] + 5 * S, b[1] + 4 * S), sn, font=font('bahnschrift.ttf', 25), fill=(25, 27, 30, 255))

# ---------- light wear: a few scuffs, slightly faded edges ----------
small = img.resize((W, W), Image.LANCZOS)
random.seed(17)
px = small.load()
for name, (x0, y0, x1, y1) in REG.items():
    if name.startswith('tape') or name.startswith('serial'):
        continue
    for _ in range(int((x1 - x0) * (y1 - y0) / 900)):
        x = random.randint(x0, x1 - 1); y = random.randint(y0, y1 - 1)
        r, g, b_, a = px[x, y]
        if a > 0:
            k = random.uniform(0.82, 0.95)
            px[x, y] = (int(r * k), int(g * k), int(b_ * k), a)
os.makedirs(OUT, exist_ok=True)
small.save(os.path.join(OUT, 'dumpDecals_diffuse.png'))
json.dump({'size': W, 'regions': REG, 'serials': SERIALS}, open(os.path.join(OUT, 'regions.json'), 'w'), indent=1)
print('decals', len(REG), 'regions')
