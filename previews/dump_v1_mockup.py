"""Dump Truck Pro Edition mock-up v1 (Pillow). Run: python -I dump_v1_mockup.py <out.png>

Truck root coordinates like the flatbed mock-ups (ground ~0.30 below the root, 92 px per metre).
3-way tipper body on the FH16 8x4 Tag chassis, shop choice of standard (18 m3) or high (24 m3) sides,
side walls and tailgate hinged at the top.
"""
import math
import sys
from PIL import Image, ImageDraw, ImageFont

G = 0.30
S = 92


def font(sz, bold=False):
    for f in (('arialbd.ttf' if bold else 'arial.ttf'), 'arial.ttf'):
        try:
            return ImageFont.truetype(f, sz)
        except Exception:
            pass
    return ImageFont.load_default()


F1, F2, F3 = font(32, True), font(20), font(17)

# body (truck root coords)
B_F, B_R = 1.45, -4.85          # body front / rear: 6.30 m outside, 6.20 m inside
FLOOR = 1.55                    # inside floor top
UNDER = 1.42                    # body underside (on the tipping frame)
W_OUT, W_IN = 2.50, 2.36
SIDES = {'std': 1.25, 'high': 1.65}   # inside wall height
PIVOT_R = (B_R + 0.10, 1.30)    # rear tipping pivot (z, y)
BODY, BODY_D, RIB = (232, 176, 40), (170, 120, 20), (200, 145, 25)
STEEL, LOAD, LOAD_D = (45, 45, 48), (150, 140, 125), (115, 105, 92)
PW, PH, TOPM = int(12.4 * S), int(5.6 * S), 120


def vol(h):
    return (B_F - B_R - 0.10) * W_IN * h


def rot(p, c, a):
    s, co = math.sin(a), math.cos(a)
    x, y = p[0] - c[0], p[1] - c[1]
    return (c[0] + x * co - y * s, c[1] + x * s + y * co)


def chassis_and_cab(d, Q, R):
    R(-6.6, 5.8, G - 0.4, G, fill=(150, 135, 110))
    R(-4.84, 4.3, 0.92, 1.18, fill=(60, 60, 60))
    for z, r in ((3.059, 0.536), (-0.74, 0.538), (-2.11, 0.538), (-3.49, 0.538)):
        cx = Q(z, 0)[0]; cy = Q(0, G + r)[1]; rr = r * S
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=(35, 35, 35))
        d.ellipse([cx - 0.25 * S, cy - 0.25 * S, cx + 0.25 * S, cy + 0.25 * S], fill=(170, 170, 170))
    d.polygon([Q(1.71, 1.35), Q(4.55, 1.35), Q(4.62, 2.2), Q(4.42, 3.69), Q(4.30, 3.738), Q(1.71, 3.738)],
              fill=(240, 240, 238), outline=(90, 90, 90))
    d.polygon([Q(4.06, 2.55), Q(4.38, 2.55), Q(4.30, 3.35), Q(4.06, 3.35)], fill=(120, 150, 170))
    R(3.17, 4.04, 2.38, 3.22, fill=(120, 150, 170))
    # tipping frame + rear light bar + underrun
    R(B_R + 0.1, B_F, 1.18, UNDER, fill=(70, 70, 72))
    R(B_R - 0.05, B_R + 0.15, 0.62, 0.78, fill=(60, 60, 60))
    R(B_R - 0.06, B_R + 0.05, 1.20, 1.38, fill=(200, 40, 40))


def side_panel(title, sub, h, tip=0.0, load=True):
    im = Image.new('RGB', (PW, PH + TOPM), (245, 243, 236))
    d = ImageDraw.Draw(im, 'RGBA')

    def Q(z, y):
        return (int((z + 6.6) * S), int(TOPM + PH - 0.35 * S - (y - G) * S))

    def R(z0, z1, y0, y1, **kw):
        d.rectangle([Q(min(z0, z1), max(y0, y1)), Q(max(z0, z1), min(y0, y1))], **kw)

    chassis_and_cab(d, Q, R)
    a = math.radians(tip)

    def P(pts, **kw):
        d.polygon([Q(*rot(p, PIVOT_R, a)) for p in pts], **kw)

    top = FLOOR + h
    if tip > 0:   # front ram
        base = (0.9, 1.18); head = rot((0.9, UNDER), PIVOT_R, a)
        d.line([Q(*base), Q(*head)], fill=(150, 150, 155), width=14)
        d.line([Q(*base), Q(*rot((0.9, UNDER + 0.0), PIVOT_R, a * 0.5))], fill=(90, 90, 95), width=20)
    # body: floor + front wall (with cab guard) + side wall
    P([(B_F, UNDER), (B_R, UNDER), (B_R, top), (B_F - 0.05, top), (B_F, top + 0.05)], fill=BODY, outline=BODY_D)
    P([(B_F, top), (B_F + 0.25, top + 0.08), (B_F + 0.25, top + 0.14), (B_F - 0.05, top + 0.10)],
      fill=BODY_D)                                                                   # cab guard lip
    P([(B_F, UNDER), (B_R, UNDER), (B_R, FLOOR), (B_F, FLOOR)], fill=BODY_D)         # floor edge
    for k in range(6):                                                               # side ribs
        z = B_F - 0.35 - k * (B_F - B_R - 0.7) / 5
        P([(z + 0.04, FLOOR), (z - 0.04, FLOOR), (z - 0.04, top), (z + 0.04, top)], fill=RIB)
    P([(B_F, top - 0.08), (B_R, top - 0.08), (B_R, top), (B_F, top)], fill=BODY_D)  # top rail
    # side-wall top hinges
    for k in range(4):
        z = B_F - 0.6 - k * 1.7
        c = Q(*rot((z, top - 0.04), PIVOT_R, a))
        d.ellipse([c[0] - 5, c[1] - 5, c[0] + 5, c[1] + 5], fill=STEEL)
    # tailgate: hinged at the top rear corner, hangs plumb when tipped
    hinge = rot((B_R, top), PIVOT_R, a)
    gate_h = h + 0.13
    swing = a  # gate stays vertical
    gate = [(0, 0), (-0.08, 0), (-0.08, -gate_h), (0, -gate_h)]
    if tip == 0:
        g = [(hinge[0] + x, hinge[1] + y) for x, y in gate]
    else:
        g = [rot((hinge[0] + x, hinge[1] + y), hinge, -swing + a) for x, y in gate]
        g = [(hinge[0] + x, hinge[1] + y) for x, y in gate]
    d.polygon([Q(*p) for p in g], fill=BODY_D, outline=(120, 85, 10))
    d.ellipse([Q(*hinge)[0] - 6, Q(*hinge)[1] - 6, Q(*hinge)[0] + 6, Q(*hinge)[1] + 6], fill=STEEL)
    if load and tip == 0:
        d.polygon([Q(B_F - 0.1, top - 0.1), Q(B_R + 0.1, top - 0.1), Q(B_R + 0.6, top + 0.15),
                   Q((B_F + B_R) / 2, top + 0.35), Q(B_F - 0.6, top + 0.15)], fill=LOAD, outline=LOAD_D)
    if load and tip > 0:
        # load sliding out of the open tail
        lo = rot((B_R, UNDER), PIVOT_R, a)
        hi = rot((B_R, FLOOR + h * 0.7), PIVOT_R, a)
        d.polygon([Q(*lo), Q(*hi), Q(lo[0] - 0.9, G), Q(lo[0] + 0.25, G)], fill=LOAD + (220,), outline=LOAD_D)
        d.polygon([Q(lo[0] - 1.6, G), Q(lo[0] - 0.6, G + 0.55), Q(lo[0] + 0.3, G)], fill=LOAD, outline=LOAD_D)
        inner = [rot(p, PIVOT_R, a) for p in ((B_F - 0.1, FLOOR + 0.05), (B_F - 0.1, FLOOR + h * 0.35),
                                               (B_R + 0.1, FLOOR + h * 0.7), (B_R + 0.1, FLOOR + 0.05))]
        d.polygon([Q(*p) for p in inner], fill=LOAD + (150,))
    d.text((16, 12), title, fill=(20, 20, 20), font=F1)
    d.text((16, 54), sub, fill=(50, 50, 50), font=F2)
    d.text((16, 84), 'side view to scale (Volvo FH16 8x4 Tag, Sleeper cab, same chassis as the Box Truck)',
           fill=(90, 90, 90), font=F3)
    if tip == 0:
        # height callout
        x = Q(B_R - 0.6, 0)[0]
        y0, y1 = Q(0, G)[1], Q(0, top)[1]
        d.line([(x, y0), (x, y1)], fill=(30, 30, 30), width=2)
        d.text((x - 120, (y0 + y1) // 2 - 10), '%.2f m' % (top - G), fill=(30, 30, 30), font=F2)
    return im


def rear_panel(h):
    im = Image.new('RGB', (PW, PH + TOPM), (245, 243, 236))
    d = ImageDraw.Draw(im, 'RGBA')
    top = FLOOR + h
    for cx, tip, lab in ((PW * 0.17, 0, 'at rest'), (PW * 0.50, 45, 'tipping LEFT'), (PW * 0.83, -45, 'tipping RIGHT')):
        def Q(x, y, cx=cx):
            return (int(cx + x * S), int(TOPM + PH - 0.35 * S - (y - G) * S))

        d.rectangle([Q(-1.85, G), Q(1.85, G - 0.4)], fill=(150, 135, 110))
        for x in (-1.0, 1.0):
            c = Q(x, G + 0.538)
            d.rectangle([c[0] - 0.28 * S, c[1] - 0.538 * S, c[0] + 0.28 * S, c[1] + 0.538 * S], fill=(35, 35, 35))
        d.rectangle([Q(-0.55, UNDER), Q(0.55, 1.18)], fill=(70, 70, 72))
        a = math.radians(tip)
        side = 1 if tip < 0 else -1          # screen x of the tipping edge (viewer looks forward from behind)
        piv = (side * (W_OUT / 2 - 0.05), 1.30)

        def P(pts, **kw):
            d.polygon([Q(*rot(p, piv, a)) for p in pts], **kw)

        hw = W_OUT / 2
        P([(-hw, UNDER), (hw, UNDER), (hw, top), (-hw, top)], fill=BODY, outline=BODY_D)
        P([(-hw + 0.07, FLOOR), (hw - 0.07, FLOOR), (hw - 0.07, top - 0.06), (-hw + 0.07, top - 0.06)],
          fill=BODY_D)                                                                   # tailgate face
        for k in range(1, 5):
            yy = FLOOR + k * h / 5
            P([(-hw + 0.07, yy), (hw - 0.07, yy), (hw - 0.07, yy + 0.03), (-hw + 0.07, yy + 0.03)], fill=RIB)
        if tip != 0:
            # side wall on the tipping side: hinged at the top, hangs plumb, opening the bottom
            hinge = rot((side * hw, top), piv, a)
            d.line([Q(*hinge), Q(hinge[0], hinge[1] - (h + 0.13))], fill=(150, 105, 15), width=9)
            d.ellipse([Q(*hinge)[0] - 6, Q(*hinge)[1] - 6, Q(*hinge)[0] + 6, Q(*hinge)[1] + 6], fill=STEEL)
            lo = rot((side * hw, UNDER), piv, a)
            d.polygon([Q(*lo), Q(*rot((side * hw, FLOOR + h * 0.6), piv, a)),
                       Q(lo[0] + side * 0.8, G), Q(lo[0] - side * 0.2, G)], fill=LOAD + (220,), outline=LOAD_D)
            base = (0.0, 1.18); head = rot((-side * 0.3, UNDER), piv, a)
            d.line([Q(*base), Q(*head)], fill=(150, 150, 155), width=12)
        else:
            d.polygon([Q(-hw + 0.1, top + 0.0), Q(hw - 0.1, top), Q(0, top + 0.35)], fill=LOAD, outline=LOAD_D)
        d.rectangle([Q(-hw, 0.78), Q(hw, 0.62)], fill=(60, 60, 60))
        d.text((Q(-0.9, 0)[0], TOPM + 6), 'rear view, ' + lab, fill=(20, 20, 20), font=F2)
    d.text((16, 12), '3-way tipping: rear, left or right (key picks the side)', fill=(20, 20, 20), font=F1)
    d.text((16, 54), 'side walls and tailgate hang from top hinges and swing open by themselves as the body lifts',
           fill=(50, 50, 50), font=F2)
    return im


hs, hh = SIDES['std'], SIDES['high']
panels = [
    side_panel('Option 1: standard sides, about %.0f m3' % vol(hs),
               'steel 3-way tipper body, %.2f x %.2f m inside, %.2f m walls, cab guard over the front' %
               (B_F - B_R - 0.10, W_IN, hs), hs),
    side_panel('Option 2: high sides, about %.0f m3' % vol(hh),
               'same body with %.2f m walls for light loads (grain, chaff, silage, wood chips)' % hh, hh),
    side_panel('Tipping to the rear (about 50 degrees)',
               'front ram lifts the body on the rear pivot; the top-hinged tailgate swings open', hs, tip=50),
    rear_panel(hs),
]
out = Image.new('RGB', (PW, sum(p.height for p in panels) + 20 * (len(panels) - 1)), (255, 255, 255))
y = 0
for p in panels:
    out.paste(p, (0, y)); y += p.height + 20
out.save(sys.argv[1]); print(out.size)
