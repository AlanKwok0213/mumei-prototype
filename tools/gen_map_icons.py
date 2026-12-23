# Generate pictorial node icons (no characters) for map options A/B/C.
# Draws each icon at high resolution with PIL, then downscales to 128x128.
import math, random
from PIL import Image, ImageDraw, ImageFilter, ImageChops

S = 512          # working canvas
OUT = 128

def new():
    return Image.new("RGBA", (S, S), (0, 0, 0, 0))

def vgrad(stops, box=None):
    """vertical gradient image; stops = [(t, (r,g,b,a)), ...]"""
    g = Image.new("RGBA", (S, S))
    px = g.load()
    stops = sorted(stops)
    for y in range(S):
        t = y / (S - 1)
        for i in range(len(stops) - 1):
            t0, c0 = stops[i]; t1, c1 = stops[i + 1]
            if t0 <= t <= t1:
                f = 0 if t1 == t0 else (t - t0) / (t1 - t0)
                c = tuple(int(c0[k] + (c1[k] - c0[k]) * f) for k in range(4))
                break
        else:
            c = stops[-1][1]
        for x in range(S):
            px[x, y] = c
    return g

def rgrad(cx, cy, r, inner, outer):
    g = Image.new("RGBA", (S, S))
    px = g.load()
    for y in range(S):
        for x in range(S):
            d = min(1.0, math.hypot(x - cx, y - cy) / r)
            px[x, y] = tuple(int(inner[k] + (outer[k] - inner[k]) * d) for k in range(4))
    return g

def noise(seed=1, amt=18):
    rnd = random.Random(seed)
    n = Image.new("L", (S // 4, S // 4))
    n.putdata([128 + rnd.randint(-amt, amt) for _ in range((S // 4) ** 2)])
    return n.resize((S, S), Image.BICUBIC).filter(ImageFilter.GaussianBlur(2))

def paint(mask, grad, seed=1, tex=14):
    """fill mask with gradient + subtle painterly noise"""
    g = grad.copy()
    if tex:
        n = noise(seed, tex).convert("RGB")
        rgb = ImageChops.overlay(g.convert("RGB"), n)
        g = Image.merge("RGBA", (*rgb.split(), g.split()[3]))
    layer = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    layer.paste(g, (0, 0), mask)
    return layer

def mask_poly(pts):
    m = Image.new("L", (S, S), 0); ImageDraw.Draw(m).polygon(pts, fill=255); return m

def mask_ellipse(box):
    m = Image.new("L", (S, S), 0); ImageDraw.Draw(m).ellipse(box, fill=255); return m

def outline(layer, mask, width=10, color=(14, 12, 10, 235)):
    """dark ink outline around mask, drawn under layer"""
    big = mask.filter(ImageFilter.MaxFilter(width * 2 + 1))
    o = Image.new("RGBA", (S, S), color)
    base = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    base.paste(o, (0, 0), big)
    base.alpha_composite(layer)
    return base

def rot(pts, ang, cx=S / 2, cy=S / 2):
    a = math.radians(ang); c, s = math.cos(a), math.sin(a)
    return [(cx + (x - cx) * c - (y - cy) * s, cy + (x - cx) * s + (y - cy) * c) for x, y in pts]

def finish(img, name, outdir):
    img = img.resize((OUT, OUT), Image.LANCZOS)
    img.save(f"{outdir}/icon_{name}.png")

# ---------------- swords ----------------
STEEL = [(0, (245, 250, 255, 255)), (0.5, (196, 214, 234, 255)), (1, (120, 146, 176, 255))]
GOLD = [(0, (255, 232, 150, 255)), (0.5, (226, 180, 78, 255)), (1, (150, 106, 34, 255))]

def sword_masks(cx, top, tip_y, w, guard_y, pommel_y):
    blade = [(cx - w, top + w * 1.2), (cx, top), (cx + w, top + w * 1.2), (cx + w, guard_y), (cx - w, guard_y)]
    # guard
    gw = w * 3.2
    guard = [(cx - gw, guard_y - 6), (cx + gw, guard_y - 6), (cx + gw, guard_y + 18), (cx - gw, guard_y + 18)]
    grip = [(cx - w * 0.55, guard_y + 18), (cx + w * 0.55, guard_y + 18), (cx + w * 0.55, pommel_y - 14), (cx - w * 0.55, pommel_y - 14)]
    return blade, guard, grip

def draw_sword(img, ang, cx=256, top=40, guard_y=350, pommel_y=470, w=30, blade_col=STEEL):
    blade, guard, grip = sword_masks(cx, top, None, w, guard_y, pommel_y)
    parts = [
        (mask_poly(rot(blade, ang, cx, 256)), vgrad(blade_col), 3),
        (mask_poly(rot(guard, ang, cx, 256)), vgrad(GOLD), 4),
        (mask_poly(rot(grip, ang, cx, 256)), vgrad([(0, (120, 70, 40, 255)), (1, (70, 38, 22, 255))]), 5),
    ]
    pr = w * 0.95
    pm = Image.new("L", (S, S), 0)
    px, py = rot([(cx, pommel_y - 6)], ang, cx, 256)[0]
    ImageDraw.Draw(pm).ellipse((px - pr, py - pr, px + pr, py + pr), fill=255)
    parts.append((pm, vgrad(GOLD), 6))
    # full silhouette for outline
    sil = Image.new("L", (S, S), 0)
    for m, _, _ in parts:
        sil = ImageChops.lighter(sil, m)
    body = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    for m, g, sd in parts:
        body.alpha_composite(paint(m, g, sd, 10))
    # blade highlight ridge
    hl = mask_poly(rot([(cx - w * 0.15, top + w * 1.6), (cx + w * 0.15, top + w * 1.6), (cx + w * 0.15, guard_y - 4), (cx - w * 0.15, guard_y - 4)], ang, cx, 256))
    h = Image.new("RGBA", (S, S), (255, 255, 255, 150))
    body.paste(h, (0, 0), ImageChops.multiply(hl, parts[0][0]))
    img.alpha_composite(outline(body, sil, 9))

def icon_battle():
    img = new()
    draw_sword(img, -38)
    draw_sword(img, 38)
    return img

# ---------------- elite: horned skull, red eyes ----------------
BONE = [(0, (244, 236, 214, 255)), (0.6, (214, 200, 170, 255)), (1, (150, 134, 106, 255))]

def skull(img, cx, cy, sc, horns=True, eyes=(255, 70, 40, 255), bone=BONE):
    def P(x, y): return (cx + (x - 256) * sc, cy + (y - 256) * sc)
    def E(x0, y0, x1, y1):
        a = P(x0, y0); b = P(x1, y1); return (a[0], a[1], b[0], b[1])
    sil = Image.new("L", (S, S), 0)
    d = ImageDraw.Draw(sil)
    if horns:
        for sgn in (-1, 1):
            pts = [(256 + sgn * 120, 190), (256 + sgn * 200, 120), (256 + sgn * 225, 40),
                   (256 + sgn * 185, 110), (256 + sgn * 130, 150)]
            d.polygon([P(*p) for p in pts], fill=255)
    d.ellipse(E(96, 110, 416, 380), fill=255)           # cranium
    d.polygon([P(*p) for p in [(150, 300), (362, 300), (350, 420), (320, 460), (192, 460), (162, 420)]], fill=255)  # jaw
    body = paint(sil, vgrad(bone), 7, 12)
    out = outline(body, sil, 9)
    dd = ImageDraw.Draw(out)
    # eye sockets
    for sgn in (-1, 1):
        ex = 256 + sgn * 66
        dd.polygon([P(*p) for p in [(ex - 52, 236), (ex + 50, 226), (ex + 44, 300), (ex - 40, 306)]], fill=(16, 10, 10, 255))
        # glowing eye
        gx, gy = P(ex + 4, 266)
        r = 20 * sc
        dd.ellipse((gx - r, gy - r, gx + r, gy + r), fill=eyes)
        dd.ellipse((gx - r * 0.4, gy - r * 0.4, gx + r * 0.4, gy + r * 0.4), fill=(255, 230, 170, 255))
    # nose
    dd.polygon([P(*p) for p in [(256, 318), (232, 372), (280, 372)]], fill=(20, 14, 12, 255))
    # teeth lines
    for x in (214, 256, 298):
        a = P(x, 392); b = P(x, 458)
        dd.line((a, b), fill=(30, 22, 18, 255), width=max(2, int(9 * sc)))
    a = P(180, 392); b = P(332, 392)
    dd.line((a, b), fill=(30, 22, 18, 255), width=max(2, int(8 * sc)))
    img.alpha_composite(out)

def icon_elite():
    img = new()
    skull(img, 256, 262, 1.0, horns=True)
    return img

# ---------------- boss: crowned skull, gold crown ----------------
def icon_boss():
    img = new()
    # crown behind / above
    crown = [(110, 200), (100, 70), (176, 140), (256, 30), (336, 140), (412, 70), (402, 200)]
    cm = mask_poly(crown)
    band = mask_poly([(104, 170), (408, 170), (404, 226), (108, 226)])
    sil = ImageChops.lighter(cm, band)
    body = paint(sil, vgrad(GOLD), 9, 12)
    cd = ImageDraw.Draw(body)
    for (x, y, col) in ((256, 40, (220, 40, 50, 255)), (104, 80, (60, 120, 220, 255)), (408, 80, (60, 120, 220, 255))):
        pass
    cr = outline(body, sil, 9)
    cd = ImageDraw.Draw(cr)
    for (x, y) in ((190, 198), (256, 198), (322, 198)):
        cd.ellipse((x - 15, y - 15, x + 15, y + 15), fill=(200, 40, 60, 255), outline=(60, 20, 20, 255), width=4)
    img.alpha_composite(cr)
    skull(img, 256, 300, 0.86, horns=False, eyes=(255, 60, 40, 255))
    return img

# ---------------- chest ----------------
WOOD = [(0, (176, 116, 62, 255)), (1, (104, 62, 30, 255))]
def icon_chest():
    img = new()
    lid = Image.new("L", (S, S), 0)
    ImageDraw.Draw(lid).pieslice((70, 90, 442, 330), 180, 360, fill=255)
    body_m = mask_poly([(70, 210), (442, 210), (442, 440), (70, 440)])
    sil = ImageChops.lighter(lid, body_m)
    body = paint(sil, vgrad(WOOD), 11, 16)
    d = ImageDraw.Draw(body)
    # plank lines
    for y in (290, 365):
        d.line((76, y, 436, y), fill=(70, 40, 20, 160), width=6)
    d.line((76, 150, 436, 150), fill=(70, 40, 20, 0), width=1)
    # gold bands
    for x0 in (118, 360):
        band = mask_poly([(x0, 110), (x0 + 36, 110), (x0 + 36, 440), (x0, 440)])
        band = ImageChops.multiply(band, sil)
        body.alpha_composite(paint(band, vgrad(GOLD), 12, 8))
    # rim between lid and body
    rim = ImageChops.multiply(mask_poly([(66, 200), (446, 200), (446, 232), (66, 232)]), sil)
    body.alpha_composite(paint(rim, vgrad(GOLD), 13, 8))
    out = outline(body, sil, 9)
    d = ImageDraw.Draw(out)
    # lock plate
    d.rounded_rectangle((222, 190, 290, 290), radius=12, fill=(236, 196, 90, 255), outline=(40, 26, 10, 255), width=8)
    d.ellipse((244, 214, 268, 238), fill=(30, 20, 12, 255))
    d.polygon([(250, 232), (262, 232), (266, 266), (246, 266)], fill=(30, 20, 12, 255))
    # lid highlight
    img.alpha_composite(out)
    return img

# ---------------- shop: coin pouch ----------------
SACK = [(0, (206, 160, 104, 255)), (1, (124, 82, 44, 255))]
def icon_shop():
    img = new()
    bag = mask_ellipse((86, 170, 426, 480))
    neck = mask_poly([(190, 200), (176, 120), (336, 120), (322, 200)])
    lip = mask_ellipse((160, 92, 352, 150))
    sil = ImageChops.lighter(ImageChops.lighter(bag, neck), lip)
    body = paint(sil, rgrad(200, 260, 330, SACK[0][1], SACK[1][1]), 15, 16)
    d = ImageDraw.Draw(body)
    # folds
    d.line((196, 150, 214, 196), fill=(80, 50, 26, 170), width=7)
    d.line((316, 150, 298, 196), fill=(80, 50, 26, 170), width=7)
    # tie rope
    rope = ImageChops.multiply(mask_poly([(176, 186), (336, 186), (336, 214), (176, 214)]), sil)
    body.alpha_composite(paint(rope, vgrad([(0, (200, 60, 50, 255)), (1, (130, 30, 26, 255))]), 16, 6))
    out = outline(body, sil, 9)
    # coin emblem on the bag
    d = ImageDraw.Draw(out)
    d.ellipse((186, 266, 326, 406), fill=(240, 200, 92, 255), outline=(60, 40, 12, 255), width=9)
    d.ellipse((206, 286, 306, 386), outline=(170, 120, 40, 255), width=6)
    d.rectangle((238, 318, 274, 354), fill=(90, 60, 20, 255))
    img.alpha_composite(out)
    return img

# ---------------- rest: campfire ----------------
def icon_rest():
    img = new()
    # logs
    logs = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    lsil = Image.new("L", (S, S), 0)
    for ang in (-22, 22):
        pts = rot([(70, 392), (442, 392), (442, 452), (70, 452)], ang, 256, 422)
        m = mask_poly(pts); lsil = ImageChops.lighter(lsil, m)
    lb = paint(lsil, vgrad([(0, (150, 96, 52, 255)), (1, (80, 48, 26, 255))]), 17, 14)
    logs = outline(lb, lsil, 8)
    # flames
    outer = [(256, 40), (330, 150), (352, 200), (392, 180), (404, 270), (370, 360), (300, 400), (212, 400),
             (142, 360), (108, 270), (120, 180), (160, 200), (182, 150)]
    fm = mask_poly(outer)
    fb = paint(fm, vgrad([(0, (255, 236, 140, 255)), (0.45, (255, 160, 50, 255)), (1, (220, 70, 24, 255))]), 18, 8)
    flame = outline(fb, fm, 8, (60, 20, 10, 220))
    inner = [(256, 170), (300, 250), (312, 300), (290, 360), (256, 382), (222, 360), (200, 300), (212, 250)]
    im_ = mask_poly(inner)
    flame.alpha_composite(paint(im_, vgrad([(0, (255, 252, 210, 255)), (1, (255, 206, 90, 255))]), 19, 4))
    img.alpha_composite(flame)
    img.alpha_composite(logs)
    return img

# ---------------- event: question mark ----------------
def icon_event():
    img = new()
    m = Image.new("L", (S, S), 0)
    d = ImageDraw.Draw(m)
    # hook: arc from ~200deg to ~20deg
    d.arc((126, 50, 386, 310), 170, 395, fill=255, width=74)
    # stem curving down to centre
    d.line((352, 236, 300, 300), fill=255, width=74)
    d.line((300, 300, 262, 330), fill=255, width=70)
    d.line((262, 330, 256, 372), fill=255, width=70)
    # round caps
    for (x, y) in ((256, 372),):
        d.ellipse((x - 35, y - 35, x + 35, y + 35), fill=255)
    d.ellipse((214, 414, 298, 498), fill=255)
    body = paint(m, vgrad([(0, (226, 200, 255, 255)), (0.5, (186, 150, 240, 255)), (1, (120, 84, 190, 255))]), 21, 8)
    img.alpha_composite(outline(body, m, 9))
    return img

# ---------------- start: banner flag ----------------
def icon_start():
    img = new()
    pole = mask_poly([(126, 40), (160, 40), (160, 480), (126, 480)])
    flag = mask_poly([(160, 64), (420, 64), (372, 150), (420, 236), (160, 236)])
    tip = mask_ellipse((112, 16, 174, 70))
    sil_flag = flag
    sil_pole = ImageChops.lighter(pole, tip)
    pb = paint(sil_pole, vgrad([(0, (214, 176, 120, 255)), (1, (130, 92, 52, 255))]), 23, 8)
    img.alpha_composite(outline(pb, sil_pole, 8))
    fb = paint(sil_flag, vgrad([(0, (120, 226, 170, 255)), (1, (40, 140, 100, 255))]), 24, 10)
    img.alpha_composite(outline(fb, sil_flag, 8))
    # shrink and centre so the pole stays inside the round marker
    k = 0.78
    small = img.resize((int(S * k), int(S * k)), Image.LANCZOS)
    out = new()
    out.alpha_composite(small, (int(S * (1 - k) / 2) + 8, int(S * (1 - k) / 2)))
    return out

ICONS = dict(battle=icon_battle, elite=icon_elite, chest=icon_chest, shop=icon_shop,
             rest=icon_rest, event=icon_event, boss=icon_boss, start=icon_start)

# ---------------- difficulty skulls (small badges, not node markers) ----------------
def diff_skull(tier):
    img = new()
    if tier == 1:
        bone = [(0, (246, 242, 230, 255)), (1, (176, 172, 160, 255))]; eyes = (30, 26, 24, 255)
    elif tier == 2:
        bone = [(0, (255, 226, 130, 255)), (1, (196, 140, 40, 255))]; eyes = (50, 26, 8, 255)
    elif tier == 3:
        bone = [(0, (255, 140, 110, 255)), (1, (176, 40, 30, 255))]; eyes = (40, 6, 6, 255)
    else:
        bone = [(0, (236, 196, 255, 255)), (1, (140, 60, 210, 255))]; eyes = (150, 255, 240, 255)
    if tier == 4:
        # purple aura
        aura = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        ad = ImageDraw.Draw(aura)
        for rr, al in ((236, 40), (210, 60), (184, 80)):
            ad.ellipse((256 - rr, 262 - rr, 256 + rr, 262 + rr), fill=(170, 70, 255, al))
        aura = aura.filter(ImageFilter.GaussianBlur(26))
        img.alpha_composite(aura)
        # ornate ring with spikes
        ring = Image.new("L", (S, S), 0); rd = ImageDraw.Draw(ring)
        rd.ellipse((70, 76, 442, 448), outline=255, width=16)
        for k in range(8):
            a = math.radians(k * 45 - 90)
            cx, cy = 256 + 186 * math.cos(a), 262 + 186 * math.sin(a)
            tx, ty = 256 + 232 * math.cos(a), 262 + 232 * math.sin(a)
            px, py = -math.sin(a) * 16, math.cos(a) * 16
            rd.polygon([(cx + px, cy + py), (tx, ty), (cx - px, cy - py)], fill=255)
        rb = paint(ring, vgrad([(0, (240, 210, 255, 255)), (1, (150, 70, 220, 255))]), 31, 6)
        img.alpha_composite(outline(rb, ring, 6, (30, 8, 50, 230)))
    sc = 0.92 if tier != 4 else 0.66
    skull(img, 256, 262 if tier != 4 else 268, sc, horns=False, eyes=eyes, bone=bone)
    if tier != 4:
        # dark halo so the badge reads on busy map art
        pass
    return img

for t in (1, 2, 3, 4):
    ICONS[f"diff{t}"] = (lambda t=t: diff_skull(t))

if __name__ == "__main__":
    import sys
    outdir = sys.argv[1]
    for k, f in ICONS.items():
        finish(f(), k, outdir)
    print("ok", outdir)
