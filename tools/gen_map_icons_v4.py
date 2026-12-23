# Polished painted node icons (v2) for map options A/B/C.
# High-resolution (1024px) rendering with numpy/cv2 shading, downscaled to 256px.
import math, random, os, sys
import numpy as np
import cv2
from PIL import Image, ImageDraw, ImageFilter

S = 1024
OUT = 256
SS = 4  # mask supersampling

LIGHT = np.array([-0.55, -0.72, 0.42]); LIGHT /= np.linalg.norm(LIGHT)

# ---------------------------------------------------------------- masks
def _blank():
    return Image.new("L", (S * SS, S * SS), 0)

def _fin(m):
    return np.asarray(m.resize((S, S), Image.LANCZOS)).astype(np.float32) / 255.0

def _P(pts):
    return [(x * SS, y * SS) for x, y in pts]

def poly(pts):
    m = _blank(); ImageDraw.Draw(m).polygon(_P(pts), fill=255); return _fin(m)

def ell(box):
    m = _blank(); ImageDraw.Draw(m).ellipse([v * SS for v in box], fill=255); return _fin(m)

def rrect(box, r):
    m = _blank(); ImageDraw.Draw(m).rounded_rectangle([v * SS for v in box], radius=r * SS, fill=255); return _fin(m)

def line(pts, w, closed=False):
    m = _blank(); d = ImageDraw.Draw(m)
    p = _P(pts) + ([_P(pts)[0]] if closed else [])
    d.line(p, fill=255, width=int(w * SS), joint="curve")
    for q in (p[0], p[-1]):
        r = w * SS / 2
        d.ellipse((q[0] - r, q[1] - r, q[0] + r, q[1] + r), fill=255)
    return _fin(m)

def arc(box, a0, a1, w):
    m = _blank(); d = ImageDraw.Draw(m)
    d.arc([v * SS for v in box], a0, a1, fill=255, width=int(w * SS))
    # round caps
    cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
    rx, ry = (box[2] - box[0]) / 2 - w / 2, (box[3] - box[1]) / 2 - w / 2
    for a in (a0, a1):
        q = (cx + rx * math.cos(math.radians(a)), cy + ry * math.sin(math.radians(a)))
        r = w / 2
        d.ellipse([(q[0] - r) * SS, (q[1] - r) * SS, (q[0] + r) * SS, (q[1] + r) * SS], fill=255)
    return _fin(m)

def U(*ms):
    out = np.zeros((S, S), np.float32)
    for m in ms: out = np.maximum(out, m)
    return out

def I(a, b): return np.minimum(a, b)
def SUB(a, b): return np.clip(a - b, 0, 1)

def rot_pts(pts, ang, cx=S / 2, cy=S / 2):
    a = math.radians(ang); c, s = math.cos(a), math.sin(a)
    return [(cx + (x - cx) * c - (y - cy) * s, cy + (x - cx) * s + (y - cy) * c) for x, y in pts]

def rot_mask(m, ang, cx=S / 2, cy=S / 2):
    M = cv2.getRotationMatrix2D((cx, cy), -ang, 1.0)
    return cv2.warpAffine(m, M, (S, S), flags=cv2.INTER_LINEAR)

def shift(m, dx, dy):
    M = np.float32([[1, 0, dx], [0, 1, dy]])
    return cv2.warpAffine(m, M, (S, S), flags=cv2.INTER_LINEAR)

def blur(m, r):
    return cv2.GaussianBlur(m, (0, 0), r) if r > 0 else m

def dilate(m, r):
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(r * 2) + 1, int(r * 2) + 1))
    b = (m > 0.5).astype(np.uint8)
    return cv2.dilate(b, k).astype(np.float32)

# ---------------------------------------------------------------- colour helpers
def C(hexs):
    hexs = hexs.lstrip("#")
    return np.array([int(hexs[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255.0

def grid():
    y, x = np.mgrid[0:S, 0:S].astype(np.float32)
    return x, y

def lerp(a, b, t):
    t = np.clip(t, 0, 1)[..., None]
    return a * (1 - t) + b * t

def grad_lin(c0, c1, p0, p1):
    """linear gradient from colour c0 at p0 to c1 at p1"""
    x, y = grid()
    d = np.array([p1[0] - p0[0], p1[1] - p0[1]], np.float32)
    t = ((x - p0[0]) * d[0] + (y - p0[1]) * d[1]) / (d @ d)
    return lerp(C(c0) if isinstance(c0, str) else c0, C(c1) if isinstance(c1, str) else c1, t)

def grad_stops(stops, p0, p1):
    x, y = grid()
    d = np.array([p1[0] - p0[0], p1[1] - p0[1]], np.float32)
    t = np.clip(((x - p0[0]) * d[0] + (y - p0[1]) * d[1]) / (d @ d), 0, 1)
    out = np.zeros((S, S, 3), np.float32)
    for i in range(len(stops) - 1):
        t0, c0 = stops[i]; t1, c1 = stops[i + 1]
        m = (t >= t0) & (t <= t1)
        f = np.where(t1 > t0, (t - t0) / max(t1 - t0, 1e-6), 0)
        seg = lerp(C(c0), C(c1), f)
        out[m] = seg[m]
    return out

def grad_rad(c_in, c_out, center, radius, power=1.0):
    x, y = grid()
    t = np.clip(np.hypot(x - center[0], y - center[1]) / radius, 0, 1) ** power
    return lerp(C(c_in), C(c_out), t)

def noise(seed=1, scale=8, octaves=3):
    rnd = np.random.default_rng(seed)
    acc = np.zeros((S, S), np.float32); amp = 1; tot = 0
    for o in range(octaves):
        n = max(2, int(scale * (2 ** o)))
        small = rnd.random((n, n)).astype(np.float32)
        acc += amp * cv2.resize(small, (S, S), interpolation=cv2.INTER_CUBIC)
        tot += amp; amp *= 0.5
    acc /= tot
    return np.clip(acc, 0, 1)

# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self):
        self.rgb = np.zeros((S, S, 3), np.float32)
        self.a = np.zeros((S, S), np.float32)

    def over(self, rgb, alpha):
        alpha = np.clip(alpha, 0, 1)
        if rgb.ndim == 1:
            rgb = np.broadcast_to(rgb, (S, S, 3))
        na = alpha + self.a * (1 - alpha)
        self.rgb = (rgb * alpha[..., None] + self.rgb * (self.a * (1 - alpha))[..., None]) / np.maximum(na, 1e-6)[..., None]
        self.a = na

    def mul(self, factor, alpha):
        """darken/tint existing pixels"""
        alpha = np.clip(alpha, 0, 1) * self.a
        if np.isscalar(factor):
            self.rgb = self.rgb * (1 - alpha[..., None] * (1 - factor))
        else:
            f = factor if factor.ndim == 3 else factor[..., None]
            self.rgb = self.rgb * (1 - alpha[..., None]) + self.rgb * f * alpha[..., None]

    def add(self, rgb, alpha):
        alpha = np.clip(alpha, 0, 1)
        if isinstance(rgb, str): rgb = C(rgb)
        if rgb.ndim == 1: rgb = np.broadcast_to(rgb, (S, S, 3))
        self.rgb = np.clip(self.rgb + rgb * alpha[..., None], 0, 1)

    def image(self):
        arr = np.dstack([np.clip(self.rgb, 0, 1), np.clip(self.a, 0, 1)])
        return Image.fromarray((arr * 255 + 0.5).astype(np.uint8), "RGBA")

def edt(mask):
    return cv2.distanceTransform((mask > 0.5).astype(np.uint8), cv2.DIST_L2, 5)

def normals(mask, smooth=10.0):
    d = edt(mask)
    d = blur(d, smooth)
    gy, gx = np.gradient(d)
    n = np.hypot(gx, gy)
    # slope: steep near edges
    slope = np.clip(1.0 - n * 1.6, 0, 1)  # not used directly
    nx, ny = -gx, -gy
    m = np.hypot(nx, ny) + 1e-6
    return nx / m, ny / m, d

def shade_bevel(mask, depth=26.0, strength=0.55, smooth=9.0, spec=0.35, shininess=18):
    """returns a multiplier map (S,S) giving top-left lit bevel"""
    d = blur(edt(mask), smooth)
    gy, gx = np.gradient(d)
    # height field: rounded bevel
    h = np.clip(d / depth, 0, 1)
    h = np.sin(h * math.pi / 2)
    gy, gx = np.gradient(blur(h, 2.0))
    nz = 1.0 / (1.0 + 0)  # placeholder
    scale = 60.0
    nx, ny = -gx * scale, -gy * scale
    nz = np.ones_like(nx)
    ln = np.sqrt(nx * nx + ny * ny + nz * nz)
    nx, ny, nz = nx / ln, ny / ln, nz / ln
    diff = nx * LIGHT[0] + ny * LIGHT[1] + nz * LIGHT[2]
    base = LIGHT[2]
    mult = 1.0 + strength * (diff - base) / max(base, 1e-3) * 0.9
    # specular (half vector with view (0,0,1))
    H = LIGHT + np.array([0, 0, 1.0]); H /= np.linalg.norm(H)
    sp = np.clip(nx * H[0] + ny * H[1] + nz * H[2], 0, 1) ** shininess
    return mult.astype(np.float32), (sp * spec).astype(np.float32)

def rim_shadow(mask, width=18, strength=0.45):
    d = edt(mask)
    t = np.clip(1 - d / width, 0, 1)
    return (t ** 1.5) * strength

def outline_alpha(mask, width):
    return dilate(mask, width)

# ---------------------------------------------------------------- generic painted part
OUTLINE_K = 0.42      # v3: thinner rim lines
BEVEL_K = 0.78        # v3: subtler bevel lighting

def part(cv, mask, base, outline=11, outline_col="#0d0a08", bevel=0.5, depth=26, spec=0.3,
         texture=None, tex_amt=0.0, shadow_rgb=None, ao=0.35, shadow=True, smooth=9.0):
    """draw a painted shape with a thin dark rim, subtle bevel and weathered surface"""
    outline = outline * OUTLINE_K
    bevel = bevel * BEVEL_K
    spec = spec * 0.55
    if shadow:
        sh = blur(shift(dilate(mask, outline + 2), 8, 14), 18)
        cv.over(C("#000000"), sh * 0.5)
    if outline > 0:
        cv.over(C(outline_col), outline_alpha(mask, outline) * 0.92)
    col = base.copy() if base.ndim == 3 else np.broadcast_to(base, (S, S, 3)).copy()
    if texture is not None and tex_amt > 0:
        col = col * (1 + (texture - 0.5)[..., None] * tex_amt * 2)
    # painterly surface: broad brush mottling + fine grain
    mott = noise(71, 5, 4)
    col = col * (1 + (mott - 0.5)[..., None] * 0.16)
    grain = noise(72, 90, 2)
    col = col * (1 + (grain - 0.5)[..., None] * 0.07)
    mult, sp = shade_bevel(mask, depth=depth, strength=bevel, smooth=smooth, spec=spec, shininess=10)
    col = col * mult[..., None] + sp[..., None]
    if ao > 0:
        col = col * (1 - rim_shadow(mask, 22, ao * 1.1))[..., None]
    # grime settling near the lower/right edges
    d = edt(mask)
    x, y = grid()
    lowside = np.clip(((x - 512) * 0.45 + (y - 512) * 0.9) / 512 + 0.5, 0, 1)
    grime = np.clip(1 - d / 40, 0, 1) * lowside * (0.4 + 0.6 * noise(73, 7, 3))
    col = col * (1 - 0.28 * grime)[..., None]
    cv.over(np.clip(col, 0, 1), mask)
    # subtle worn edge highlight on the lit side (painterly rim light, not a line)
    lit = SUB(mask, shift(mask, 5, 7))
    cv.add("#d8d0c0", blur(lit, 2.5) * mask * 0.16)

def inner_shadow(cv, mask, dx, dy, width, color="#000000", strength=0.5, soft=6):
    moved = shift(mask, dx, dy)
    edge = SUB(mask, moved)
    edge = blur(edge, soft)
    cv.over(C(color), edge * strength * mask)

def inner_light(cv, mask, dx, dy, width, color="#ffffff", strength=0.5, soft=5):
    inner_shadow(cv, mask, dx, dy, width, color, strength, soft)

# ---------------------------------------------------------------- shapes
def sword_parts(ang, cx=512, length_top=70, guard_y=660, w=52):
    """returns dict of masks for an upright sword, rotated by ang"""
    blade = [(cx - w, length_top + w * 1.6), (cx, length_top), (cx + w, length_top + w * 1.6),
             (cx + w * 0.92, guard_y), (cx - w * 0.92, guard_y)]
    gw = w * 2.9
    guard = rrect((cx - gw, guard_y - 4, cx + gw, guard_y + 40), 18)
    grip = rrect((cx - w * 0.42, guard_y + 36, cx + w * 0.42, guard_y + 210), 12)
    py0 = guard_y + 196
    pom = poly([(cx - w * 0.8, py0 + 6), (cx - w * 0.45, py0 - 8), (cx + w * 0.45, py0 - 8), (cx + w * 0.8, py0 + 6),
                (cx + w * 0.62, py0 + w * 1.55), (cx, py0 + w * 1.85), (cx - w * 0.62, py0 + w * 1.55)])
    out = {"blade": poly(blade), "guard": guard, "grip": grip, "pommel": pom}
    return {k: rot_mask(v, ang, cx, 512) for k, v in out.items()}

def metal_blade(cv, mask, ang, cx=512, w=52, tint=("#dfe2e2", "#9aa1a6", "#4c535a")):
    # blade with central ridge: lighter left facet, darker right facet
    a = math.radians(ang)
    # perpendicular direction
    px, py = math.cos(a), math.sin(a)
    x, y = grid()
    t = ((x - cx) * px + (y - 512) * py) / w  # -1..1 across blade
    left = lerp(C(tint[0]), C(tint[1]), np.clip(-t, 0, 1))
    right = lerp(C(tint[1]), C(tint[2]), np.clip(t, 0, 1))
    base = np.where((t < 0)[..., None], left, right)
    part(cv, mask, base, outline=11, bevel=0.25, depth=14, spec=0.1, ao=0.25)
    # ridge highlight
    ridge = np.clip(1 - np.abs(t + 0.12) / 0.18, 0, 1) ** 1.5
    cv.add("#ffffff", ridge * mask * 0.32)
    # edge glints
    edge = np.clip(1 - np.abs(np.abs(t) - 0.9) / 0.12, 0, 1)
    cv.add("#dfeaff", edge * mask * 0.15)

def gold(cv, mask, outline=11, light="#d9c48a", mid="#a8853f", dark="#4e3a18", bevel=0.55):
    base = grad_lin(light, dark, (300, 200), (760, 860))
    base = lerp(base, np.broadcast_to(C(mid), (S, S, 3)), 0.35)
    part(cv, mask, base, outline=outline, bevel=bevel, depth=22, spec=0.45)

# ================================================================ ICONS
def icon_battle():
    cv = Canvas()
    for ang in (-40, 40):
        p = sword_parts(ang)
        # grip (leather, wrapped)
        part(cv, p["grip"], grad_lin("#5e4430", "#241a12", (380, 300), (700, 800)), outline=11, bevel=0.45, depth=16)
        a = math.radians(ang)
        for k in range(5):
            yy = 712 + k * 32
            pts = rot_pts([(470, yy), (556, yy + 16)], ang)
            cv.over(C("#2a140a"), I(line(pts, 9), p["grip"]) * 0.7)
            pts2 = rot_pts([(470, yy - 6), (556, yy + 10)], ang)
            cv.over(C("#8a7050"), I(line(pts2, 4), p["grip"]) * 0.35)
        metal_blade(cv, p["blade"], ang)
        # fuller groove
        cx = 512
        f = rot_pts([(cx - 7, 250), (cx + 7, 250), (cx + 6, 640), (cx - 6, 640)], ang)
        fm = I(poly(f), p["blade"])
        cv.mul(0.72, blur(fm, 2))
        cv.add("#ffffff", blur(shift(fm, -6, 0), 2) * p["blade"] * 0.18)
        for (yy, side) in ((300, 1), (420, -1), (520, 1)):
            nk = rot_pts([(cx + side * 52 * 0.95, yy), (cx + side * 52 * 0.62, yy + 14), (cx + side * 52 * 0.95, yy + 26)], ang)
            cv.mul(0.55, blur(I(poly(nk), p["blade"]), 1.5))
        iron(cv, p["guard"], outline=10, light="#a4a29a", mid="#66645c", dark="#2c2a26", bevel=0.55)
        rust(cv, p["guard"], 64, 0.35)
        iron(cv, p["pommel"], outline=10, light="#a4a29a", mid="#66645c", dark="#2c2a26", bevel=0.6)
        rust(cv, p["pommel"], 65, 0.3)
    return cv


def skull_shape(cx, cy, sc, horns=False, jaw=True):
    """v4 evil skull: angular cranium, flared sharp cheekbones, hollowed cheeks, narrow chin"""
    def P(x, y): return (cx + (x - 512) * sc, cy + (y - 512) * sc)
    def E(x0, y0, x1, y1):
        a = P(x0, y0); b = P(x1, y1); return (a[0], a[1], b[0], b[1])
    cran = poly([P(*p) for p in [
        (318, 180), (416, 152), (608, 152), (706, 180),          # flatter, harder top
        (800, 262), (828, 380),                                  # sides
        (862, 462), (846, 524), (812, 584),                      # flared cheekbone
        (716, 604), (676, 646),                                  # hollow under cheek
        (668, 700),
        (356, 700),
        (348, 646), (308, 604), (212, 584),                      # hollow + cheekbone (left)
        (178, 524), (162, 462),
        (196, 380), (224, 262)]])
    parts = [cran]
    if jaw:
        parts.append(poly([P(*p) for p in [(352, 600), (672, 600), (652, 770), (624, 836),
                                           (584, 884), (540, 906), (484, 906), (440, 884),
                                           (400, 836), (372, 770)]]))
    if horns:
        for sgn in (-1, 1):
            pts = [(512 + sgn * 230, 330), (512 + sgn * 380, 230), (512 + sgn * 440, 60),
                   (512 + sgn * 470, 120), (512 + sgn * 420, 290), (512 + sgn * 300, 400)]
            parts.append(poly([P(*p) for p in pts]))
    return U(*parts), P, E

def _chip(sil, pts_list, P):
    for pts in pts_list:
        sil = SUB(sil, poly([P(*p) for p in pts]))
    return sil

def draw_skull(cv, cx, cy, sc, bone_cols, eye_glow=None, horns=False, outline=12, cracks=True, teeth_dark="#1a1210"):
    sil, P, E = skull_shape(cx, cy, sc, horns=horns)
    # jagged chips: broken crown edge, chipped cheekbone, broken jaw corner
    sil = _chip(sil, [
        [(372, 150), (392, 176), (414, 150), (400, 140)],
        [(846, 470), (812, 486), (830, 520)],
        [(394, 830), (420, 812), (424, 850)],
    ], P)
    base = grad_rad(bone_cols[0], bone_cols[2], P(400, 330), 640 * sc, 1.0)
    base = lerp(base, np.broadcast_to(C(bone_cols[1]), (S, S, 3)), 0.3)
    part(cv, sil, base, outline=outline, bevel=0.62, depth=66 * sc, spec=0.1, texture=noise(5, 6), tex_amt=0.14, ao=0.5)
    # age stains and pitting
    st = noise(81, 5, 4)
    stain = np.clip(st - 0.50, 0, 1) * 1.9
    _sf = (np.clip(C(bone_cols[2]) / np.maximum(C(bone_cols[1]), 1e-3), 0, 1) * 0.9)[None, None, :]
    cv.mul(_sf, np.clip(stain, 0, 1) * sil * 0.6)
    pit = noise(82, 22, 2)
    cv.mul(0.75, np.clip(pit - 0.66, 0, 1) * 3.0 * sil * 0.6)
    # temple hollows
    for sgn in (-1, 1):
        xa, xb = sorted([512 + sgn * 200, 512 + sgn * 310]); tp = ell(E(xa, 290, xb, 410))
        cv.mul(0.8, blur(I(tp, sil), 18) * 0.85)
    # sunken cheeks below the sharp cheekbones
    for sgn in (-1, 1):
        xa, xb = sorted([512 + sgn * 120, 512 + sgn * 230]); ch = ell(E(xa, 600, xb, 700))
        cv.mul(0.62, blur(I(ch, sil), 16) * 0.9)
        # cheekbone ridge highlight
        xa, xb = sorted([512 + sgn * 190, 512 + sgn * 320])
        ridge = line([P(*q) for q in ((512 + sgn * 200, 560), (512 + sgn * 318, 500))], 16 * sc)
        cv.add(bone_cols[0], blur(I(ridge, sil), 6) * 0.28)
        shadow = line([P(*q) for q in ((512 + sgn * 190, 596), (512 + sgn * 312, 540))], 14 * sc)
        cv.mul(0.6, blur(I(shadow, sil), 6) * 0.8)
    # heavy V brow: shadow band sloping down toward the nose bridge (angry / menacing)
    browL = poly([P(*p) for p in [(196, 356), (330, 372), (498, 432), (498, 392), (330, 330), (206, 318)]])
    browR = poly([P(*p) for p in [(828, 356), (694, 372), (526, 432), (526, 392), (694, 330), (818, 318)]])
    cv.mul(0.62, blur(I(U(browL, browR), sil), 7) * 0.95)
    browHL = line([P(214, 318), P(330, 326), P(470, 380)], 9 * sc)
    browHR = line([P(810, 318), P(694, 326), P(554, 380)], 9 * sc)
    cv.add(bone_cols[0], blur(I(U(browHL, browHR), sil), 4) * 0.22)
    # eye sockets: deep black, angular, slanted down toward the nose
    for sgn in (-1, 1):
        if sgn < 0:
            sockpts = [(246, 420), (344, 406), (462, 484), (444, 556), (366, 592), (282, 560), (236, 486)]
        else:
            sockpts = [(778, 420), (680, 406), (562, 484), (580, 556), (658, 592), (742, 560), (788, 486)]
        sock = poly([P(*p) for p in sockpts])
        # dark halo around socket
        cv.mul(0.7, blur(SUB(dilate(sock, 22 * sc), sock), 10) * sil * 0.8)
        cv.over(C("#030202"), blur(sock, 2))
        # rim light on lower edge of socket
        cv.over(C(bone_cols[0]), blur(SUB(shift(sock, 0, 10 * sc), sock), 3) * sil * 0.35)
        cv.over(C("#000000"), blur(SUB(sock, shift(sock, 0, 16 * sc)), 4) * sock * 0.7)
        if eye_glow:
            ex = 512 + sgn * 128
            g = ell(E(ex - 34, 470, ex + 34, 538))
            cv.add(eye_glow, blur(g, 34 * sc) * 1.0)
            cv.add(eye_glow, blur(g, 14 * sc) * 0.8)
            cv.over(C(eye_glow), g * 0.95)
            cv.over(C("#ffffff"), ell(E(ex - 12, 490, ex + 10, 512)) * 0.8)
    # nose: tall inverted-heart cavity
    nose = poly([P(*p) for p in [(512, 580), (470, 672), (486, 700), (512, 690), (538, 700), (554, 672)]])
    cv.mul(0.7, blur(SUB(dilate(nose, 14 * sc), nose), 6) * sil * 0.7)
    cv.over(C("#040303"), blur(nose, 2))
    # bared, uneven teeth: dark mouth gap with jagged teeth of varying lengths
    mouth = poly([P(*p) for p in [(372, 716), (652, 716), (640, 872), (384, 872)]])
    cv.over(C("#0a0706"), I(mouth, sil))
    teeth = [
        (376, 428, 716, 800), (430, 480, 716, 890), (482, 512, 716, 806),
        (514, 544, 716, 830), (548, 598, 716, 884), (600, 650, 716, 790)]
    for (x0, x1, y0, y1) in teeth:
        tm = poly([P(*p) for p in [(x0 + 2, y0), (x1 - 2, y0), (x1 - 5, y1 - 14), ((x0 + x1) / 2, y1), (x0 + 5, y1 - 14)]])
        tg = grad_lin(bone_cols[0], bone_cols[2], P(512, y0), P(512, y1 + 20))
        cv.over(tg, I(tm, sil))
        cv.mul(0.55, I(line([P(x0 + 2, y0), P(x0 + 5, y1 - 14)], 5 * sc), tm) * 0.8)
    # lower jaw separation shadow
    cv.mul(0.6, I(line([P(370, 712), P(654, 712)], 8 * sc), sil) * 0.8)
    if cracks:
        cr = [P(600, 176), P(576, 262), P(612, 312), P(584, 366), P(600, 404)]
        cv.over(C("#140e0c"), I(line(cr, 8 * sc), sil) * 0.75)
        cv.add(bone_cols[0], I(line([(q[0] + 7 * sc, q[1]) for q in cr], 3 * sc), sil) * 0.25)
        cr2 = [P(300, 560), P(336, 600), P(316, 640), P(338, 668)]
        cv.over(C("#140e0c"), I(line(cr2, 7 * sc), sil) * 0.65)
        cr3 = [P(716, 250), P(690, 290), P(712, 330)]
        cv.over(C("#140e0c"), I(line(cr3, 6 * sc), sil) * 0.6)
    return sil

BONE = ("#d8cfb6", "#b0a488", "#665c48")

def icon_elite():
    """dark, weathered horned war helm: blackened iron, battered bone horns, ember slit"""
    cv = Canvas()
    cx = 512
    # horns: dark aged horn/bone, ridged, slightly chipped
    horns = []
    for sgn in (-1, 1):
        pts = [(cx + sgn * 190, 450), (cx + sgn * 380, 360), (cx + sgn * 480, 40),
               (cx + sgn * 500, 120), (cx + sgn * 450, 400), (cx + sgn * 300, 540)]
        horns.append(poly(pts))
    hm = U(*horns)
    hbase = grad_lin("#d2c4a4", "#5e5038", (300, 60), (760, 540))
    part(cv, hm, hbase, outline=11, bevel=0.55, depth=40, spec=0.15, texture=noise(41, 6, 4), tex_amt=0.12)
    for sgn in (-1, 1):
        for k in range(5):
            t = 0.15 + k * 0.16
            x0 = cx + sgn * (230 + 160 * t); y0 = 410 - 270 * t
            seg = line([(x0 - sgn * 44, y0 + 30), (x0 + sgn * 50, y0 - 10)], 8)
            cv.mul(0.62, I(seg, hm) * 0.85)
            seg2 = line([(x0 - sgn * 44, y0 + 40), (x0 + sgn * 50, y0)], 3)
            cv.add("#cfc2a4", I(seg2, hm) * 0.25)
    # helmet: angular nasal helm with cheek plates
    dome = ell((262, 200, 762, 760))
    face = poly([(274, 470), (750, 470), (724, 800), (640, 926), (384, 926), (300, 800)])
    helm = U(dome, face)
    steel = grad_stops([(0, "#bcc0c2"), (0.35, "#82888e"), (0.7, "#52585f"), (1, "#2e3339")], (300, 180), (760, 940))
    part(cv, helm, steel, outline=12, bevel=0.55, depth=70, spec=0.3, texture=noise(3, 5), tex_amt=0.09)
    # hammered dents
    dn = noise(42, 9, 3)
    cv.mul(0.86, np.clip(dn - 0.55, 0, 1) * helm * 1.6)
    cv.add("#a8adb0", blur(np.clip(0.42 - dn, 0, 1) * helm, 3) * 0.5)
    # crown ridge (iron)
    ridge = poly([(cx - 34, 204), (cx + 34, 204), (cx + 26, 470), (cx - 26, 470)])
    part(cv, ridge, grad_lin("#b4b8ba", "#454b52", (470, 200), (560, 480)), outline=7, bevel=0.5, depth=16, shadow=False)
    # brow band: dark iron with a bronze edge
    brow = I(poly([(256, 440), (768, 440), (760, 520), (264, 520)]), helm)
    part(cv, brow, grad_lin("#8a7650", "#3a2e1a", (300, 440), (760, 520)), outline=7, bevel=0.5, depth=16, shadow=False)
    # eye slit with dull ember glow
    slit = poly([(292, 560), (732, 560), (712, 640), (560, 640), (512, 604), (464, 640), (312, 640)])
    cv.over(C("#060404"), dilate(slit, 7))
    cv.over(C("#140604"), slit)
    cv.add("#d8381a", blur(slit, 26) * 0.9)
    glow = poly([(320, 582), (704, 582), (690, 620), (560, 620), (512, 592), (464, 620), (334, 620)])
    cv.over(C("#e04a22"), glow)
    cv.add("#ffb060", blur(glow, 6) * 0.45)
    # nasal guard
    ng = poly([(cx - 26, 520), (cx + 26, 520), (cx + 20, 800), (cx, 830), (cx - 20, 800)])
    part(cv, ng, grad_lin("#a8adb0", "#3c424a", (480, 520), (550, 830)), outline=8, bevel=0.5, depth=14, shadow=False)
    # rivets: dull iron
    for (x, y) in ((330, 720), (694, 720), (370, 820), (654, 820), (300, 480), (724, 480)):
        rv = ell((x - 15, y - 15, x + 15, y + 15))
        cv.over(C("#0c0c0c"), dilate(rv, 4))
        cv.over(grad_rad("#b8bcbe", "#3a3e44", (x - 5, y - 5), 22), rv)
    # breath holes
    for sgn in (-1, 1):
        for k in range(3):
            x = cx + sgn * 70; y = 720 + k * 50
            cv.over(C("#08090b"), ell((x - 11, y - 11, x + 11, y + 11)))
    # scratches
    for pts in ([(360, 300), (420, 360)], [(600, 260), (660, 330)], [(330, 760), (380, 800)]):
        cv.add("#b0b4b6", blur(I(line(pts, 4), helm), 1) * 0.35)
    return cv

def crown_mask(cx, top, w, h, base_y):
    pts = [(cx - w, base_y), (cx - w * 1.05, top + h * 0.25), (cx - w * 0.5, top + h * 0.62),
           (cx, top), (cx + w * 0.5, top + h * 0.62), (cx + w * 1.05, top + h * 0.25), (cx + w, base_y)]
    return poly(pts)

def crown_mask(cx, top, w, h, base_y):
    # jagged, spiked iron crown
    pts = [(cx - w, base_y), (cx - w * 1.08, top + h * 0.12), (cx - w * 0.62, top + h * 0.55),
           (cx - w * 0.5, top + h * 0.36), (cx - w * 0.2, top + h * 0.62),
           (cx, top - h * 0.08),
           (cx + w * 0.2, top + h * 0.62), (cx + w * 0.5, top + h * 0.36), (cx + w * 0.62, top + h * 0.55),
           (cx + w * 1.08, top + h * 0.12), (cx + w, base_y)]
    return poly(pts)

def icon_boss():
    """crowned skull of a fallen king: tarnished dark-gold spiked crown, aged bone, ember eyes"""
    cv = Canvas()
    cm = crown_mask(512, 70, 300, 330, 420)
    band = poly([(186, 356), (838, 356), (826, 486), (198, 486)])
    csil = U(cm, band)
    gbase = grad_stops([(0, "#c8aa62"), (0.4, "#9a7a38"), (0.75, "#64491c"), (1, "#34240c")], (300, 40), (760, 486))
    part(cv, csil, gbase, outline=12, bevel=0.55, depth=36, spec=0.3, texture=noise(8, 5), tex_amt=0.12)
    # crown panel ridges
    for sgn in (-1, 1):
        cv.mul(0.72, I(line([(512 + sgn * 150, 230), (512 + sgn * 150, 356)], 8), cm) * 0.8)
        cv.add("#d8c088", I(line([(512 + sgn * 150 + 7, 230), (512 + sgn * 150 + 7, 356)], 3), cm) * 0.3)
    # band rim lines
    cv.mul(0.65, I(line([(196, 376), (828, 376)], 6), band) * 0.8)
    cv.mul(0.65, I(line([(200, 466), (824, 466)], 6), band) * 0.8)
    # dark garnets set in the band
    for (x, y, r) in ((512, 422, 36), (330, 422, 27), (694, 422, 27)):
        gm = ell((x - r, y - r, x + r, y + r))
        cv.over(C("#1a1006"), dilate(gm, 7))
        cv.over(grad_rad("#b8323a", "#3a060c", (x - r * 0.3, y - r * 0.3), r * 1.6), gm)
        cv.add("#c0303a", blur(gm, 16) * 0.3)
        cv.over(C("#e8b0a8"), ell((x - r * 0.5, y - r * 0.6, x - r * 0.15, y - r * 0.25)) * 0.55)
    # patina / tarnish
    cv.mul(0.8, np.clip(noise(61, 6, 4) - 0.55, 0, 1) * csil * 1.6)
    # skull: aged bone
    draw_skull(cv, 512, 600, 0.80, ("#d8cfb6", "#b0a488", "#665c48"), eye_glow="#d8341c")
    return cv

def wood_tex(seed=2, vertical=False, freq=0.045):
    x, y = grid()
    n = noise(seed, 4, 4)
    a = x if vertical else y
    b = y if vertical else x
    grain = 0.5 + 0.5 * np.sin(a * freq * 2 * math.pi + n * 9 + np.sin(b * 0.006) * 2.0)
    fine = 0.5 + 0.5 * np.sin(a * freq * 6 * math.pi + n * 14)
    return np.clip(0.55 * grain + 0.25 * fine + 0.2 * n, 0, 1)

def iron(cv, mask, outline=8, light="#8e9090", mid="#55585a", dark="#23262a", bevel=0.55):
    base = grad_lin(light, dark, (300, 200), (760, 860))
    base = lerp(base, np.broadcast_to(C(mid), (S, S, 3)), 0.35)
    part(cv, mask, base, outline=outline, bevel=bevel, depth=22, spec=0.3, texture=noise(51, 8, 3), tex_amt=0.08)

def rust(cv, mask, seed=52, amt=0.5):
    n = noise(seed, 7, 4)
    m = np.clip(n - 0.56, 0, 1) * 2.2 * amt
    cv.over(C("#6a3a1e"), np.clip(m, 0, 1) * mask * 0.75)

def icon_chest():
    """aged iron-bound coffer: dark weathered oak, blackened iron straps, rust, heavy lock"""
    cv = Canvas()
    lid = Image.new("L", (S * SS, S * SS), 0)
    ImageDraw.Draw(lid).pieslice([v * SS for v in (130, 150, 894, 640)], 180, 360, fill=255)
    lid = _fin(lid)
    body = poly([(130, 395), (894, 395), (894, 880), (130, 880)])
    sil = U(lid, body)
    wt = wood_tex(2, False, 0.012)
    base = grad_lin("#9c6c40", "#442a16", (300, 160), (760, 880))
    part(cv, sil, base, outline=13, bevel=0.45, depth=50, spec=0.08, texture=wt, tex_amt=0.24, ao=0.45)
    # plank seams
    for yy in (560, 720):
        seam = I(line([(132, yy), (892, yy)], 9), body)
        cv.mul(0.5, seam)
        cv.add("#a8825a", I(line([(132, yy + 8), (892, yy + 8)], 4), body) * 0.25)
    # wood cracks
    for pts in ([(420, 410), (440, 520), (420, 560)], [(640, 730), (660, 820), (640, 876)]):
        cv.over(C("#160c06"), blur(I(line(pts, 6), sil), 1.5) * 0.8)
    # blackened iron bands
    for x0 in (230, 720):
        band = I(rrect((x0, 170, x0 + 76, 880), 4), sil)
        iron(cv, band, outline=7, bevel=0.6)
        rust(cv, band, 53 + x0, 0.6)
        for yy in (250, 470, 640, 810):
            rv = ell((x0 + 26, yy - 12, x0 + 50, yy + 12))
            cv.over(C("#0e0e0e"), dilate(I(rv, band), 3))
            cv.over(grad_rad("#b4b6b6", "#4a4c4e", (x0 + 34, yy - 4), 16), I(rv, band))
    # rim between lid and body
    rim = I(rrect((118, 380, 906, 440), 6), dilate(sil, 0))
    iron(cv, rim, outline=8, bevel=0.6)
    rust(cv, rim, 57, 0.5)
    # lock plate: tarnished iron
    lp = poly([(440, 372), (584, 372), (584, 540), (512, 584), (440, 540)])
    iron(cv, lp, outline=9, light="#a8a49a", mid="#66625a", dark="#2a2824", bevel=0.65)
    rust(cv, lp, 58, 0.4)
    kh = U(ell((490, 430, 534, 474)), poly([(500, 460), (524, 460), (534, 530), (490, 530)]))
    cv.over(C("#0a0604"), kh)
    # lid top highlight (muted)
    hl = blur(I(ell((230, 190, 640, 330)), lid), 18)
    cv.add("#c8a880", hl * 0.12)
    return cv


def coin(cv, x, y, r, tone="silver", outline=9):
    cm = ell((x - r, y - r, x + r, y + r))
    if tone == "silver":
        cols = ("#e4e4dc", "#a6a69c", "#565650")
    else:
        cols = ("#d4b67a", "#9a7a44", "#4a381c")
    cv.over(C("#0c0a08"), dilate(cm, outline * 0.45) * 0.92)
    cv.over(grad_rad(cols[0], cols[2], (x - r * 0.35, y - r * 0.4), r * 1.7), cm)
    rim = SUB(ell((x - r * 0.84, y - r * 0.84, x + r * 0.84, y + r * 0.84)), ell((x - r * 0.72, y - r * 0.72, x + r * 0.72, y + r * 0.72)))
    cv.mul(0.7, rim)
    cv.mul(0.88, np.clip(noise(int(x + y), 10, 3) - 0.52, 0, 1) * cm * 1.5)
    ring = SUB(ell((x - r * 0.52, y - r * 0.52, x + r * 0.52, y + r * 0.52)), ell((x - r * 0.42, y - r * 0.42, x + r * 0.42, y + r * 0.42)))
    cv.mul(0.78, ring)
    cv.add("#ffffff", blur(ell((x - r * 0.55, y - r * 0.62, x - r * 0.2, y - r * 0.3)), 6) * cm * 0.22)
    cv.mul(0.6, SUB(cm, shift(cm, -3, -7)) * 0.8)
    return cm

def icon_shop():
    """merchant's worn leather purse, cinched with cord, tarnished silver coins spilling out"""
    cv = Canvas()
    # irregular pouch body (not a perfect ball)
    bag = poly([(170, 560), (190, 450), (270, 370), (400, 340), (620, 336), (760, 380), (840, 470),
                (866, 600), (840, 760), (760, 880), (620, 940), (430, 944), (290, 890), (200, 770)])
    neck = poly([(380, 410), (356, 262), (668, 262), (644, 410)])
    lip = poly([(326, 262), (360, 214), (470, 196), (590, 200), (676, 222), (700, 266), (660, 300), (520, 312), (380, 302), (330, 286)])
    sil = U(bag, neck, lip)
    sack_tex = noise(12, 5, 4)
    base = grad_rad("#b08a60", "#4e3622", (400, 520), 640, 1.2)
    part(cv, sil, base, outline=12, bevel=0.5, depth=80, spec=0.08, texture=sack_tex, tex_amt=0.16, ao=0.45)
    # leather creases and scuffs
    for pts in ([(398, 280), (420, 400)], [(626, 280), (604, 400)], [(240, 600), (300, 820)], [(790, 600), (730, 830)], [(420, 860), (600, 880)]):
        cv.mul(0.68, blur(I(line(pts, 11), sil), 4) * 0.8)
        cv.add("#b89870", blur(I(line([(p[0] + 12, p[1]) for p in pts], 5), sil), 3) * 0.22)
    for (x, y, rr) in ((330, 520, 60), (700, 700, 70), (520, 520, 40)):
        cv.add("#c0a078", blur(I(ell((x - rr, y - rr * 0.5, x + rr, y + rr * 0.5)), sil), 10) * 0.10)
    # stitching along the lower seam
    for k in range(14):
        a = math.radians(20 + k * 10)
        x = 512 + 300 * math.cos(a); y = 640 + 250 * math.sin(a)
        st = line([(x - 10, y - 8), (x + 10, y + 8)], 5)
        cv.mul(0.6, I(st, sil) * 0.7)
    # coins spilling out of the mouth
    coin(cv, 690, 300, 66, "bronze")
    coin(cv, 420, 236, 80, "silver")
    coin(cv, 590, 206, 88, "silver")
    # cord tie
    rope = I(rrect((356, 372, 668, 428), 18), sil)
    part(cv, rope, grad_lin("#8a7450", "#3a2e1c", (360, 370), (660, 440)), outline=7, bevel=0.55, depth=18, shadow=False)
    for k in range(7):
        xx = 376 + k * 42
        cv.mul(0.65, I(line([(xx, 376), (xx + 16, 426)], 5), rope) * 0.8)
    knot = ell((474, 382, 550, 442))
    part(cv, knot, grad_lin("#94805a", "#3e3220", (480, 380), (550, 444)), outline=6, bevel=0.55, depth=16, shadow=False)
    # hanging cord ends
    cv.over(C("#0c0a08"), dilate(line([(500, 436), (470, 520)], 16), 3))
    cv.over(grad_lin("#8a7450", "#3a2e1c", (470, 436), (500, 520)), line([(500, 436), (470, 520)], 16))
    return cv

def flame_mask(pts):
    return poly(pts)

def icon_rest():
    """campfire: charred logs, deep ember-orange flames, a few sparks"""
    cv = Canvas()
    glow = ell((230, 120, 794, 860))
    cv.add("#c8541a", blur(glow, 90) * 0.28)
    wt = wood_tex(4, True, 0.02)
    # back log
    lg = rot_mask(rrect((150, 770, 874, 868), 40), -6)
    part(cv, lg, grad_lin("#5e4028", "#22140c", (200, 750), (800, 880)), outline=11, bevel=0.5, depth=36, texture=wt, tex_amt=0.22)
    # flames: irregular tongues
    outer = [(500, 50), (560, 170), (590, 260), (640, 190), (676, 250), (720, 220), (770, 320), (792, 450),
             (756, 600), (690, 720), (600, 790), (512, 812), (420, 790), (330, 720), (266, 600),
             (232, 450), (256, 330), (300, 240), (350, 290), (392, 210), (420, 270), (452, 160)]
    fm = poly(outer)
    fbase = grad_stops([(0, "#f2c46a"), (0.35, "#dc8a2e"), (0.7, "#b8501a"), (1, "#6e220c")], (512, 60), (512, 800))
    cv.over(C("#000000"), blur(shift(dilate(fm, 6), 8, 14), 14) * 0.4)
    cv.over(C("#2a0c06"), dilate(fm, 5) * 0.95)
    col = fbase * (1 + (noise(9, 5) - 0.5)[..., None] * 0.18)
    mult, sp = shade_bevel(fm, depth=50, strength=0.3, spec=0.0)
    cv.over(np.clip(col * mult[..., None], 0, 1), fm)
    cv.add("#d8702a", blur(fm, 20) * fm * 0.2)
    # mid flame
    mid = poly([(506, 250), (580, 380), (620, 470), (640, 540), (606, 660), (512, 744), (416, 660),
                (384, 540), (410, 450), (440, 380), (470, 330)])
    cv.over(grad_stops([(0, "#f8e2a0"), (0.5, "#eca844"), (1, "#d8781e")], (512, 250), (512, 744)), mid)
    # inner flame
    inn = poly([(512, 440), (556, 540), (566, 630), (512, 712), (458, 630), (468, 540)])
    cv.over(grad_lin("#fff4cc", "#f6cf78", (512, 440), (512, 712)), inn)
    cv.add("#f8dc98", blur(inn, 30) * 0.4)
    # front logs crossed, charred with lighter cut ends
    for ang in (-24, 24):
        l = rot_mask(rrect((140, 806, 884, 906), 40), ang, 512, 856)
        part(cv, l, grad_lin("#6a4628", "#241408", (200, 790), (820, 920)), outline=11, bevel=0.5, depth=36, texture=wt, tex_amt=0.22)
        # bark cracks
        for k in range(3):
            pts = rot_pts([(300 + k * 150, 830), (340 + k * 150, 880)], ang, 512, 856)
            cv.mul(0.6, blur(I(line(pts, 6), l), 1.5))
    # charred blackening near the fire centre
    ch = ell((380, 760, 650, 930))
    cv.mul(0.55, blur(ch, 30) * cv.a * 0.9)
    # embers / sparks
    for (x, y, r) in ((300, 200, 10), (720, 170, 9), (660, 110, 7), (380, 120, 8)):
        cv.add("#e8903a", blur(ell((x - r, y - r, x + r, y + r)), 5) * 0.9)
    return cv

def icon_event():
    """carved, weathered stone/iron question mark, bone-grey with a faint cold sheen"""
    cv = Canvas()
    hook = arc((262, 110, 762, 610), 160, 380, 142)
    stem = U(line([(716, 470), (600, 600)], 142), line([(600, 600), (524, 660)], 138), line([(524, 660), (512, 740)], 132))
    dot = rrect((512 - 74, 820 - 74, 512 + 74, 820 + 74), 26)
    qm = U(hook, stem, dot)
    # faint cold aura so it reads as "unknown" against the dark centre
    cv.add("#6f86a0", blur(qm, 50) * 0.22)
    base = grad_stops([(0, "#cfcabd"), (0.35, "#9d988b"), (0.7, "#66625a"), (1, "#3a3834")], (300, 100), (760, 920))
    part(cv, qm, base, outline=13, bevel=0.6, depth=56, spec=0.2, ao=0.4, texture=noise(33, 5, 4), tex_amt=0.12)
    # chiselled inner groove
    inner = SUB(qm, dilate(SUB(np.ones_like(qm), qm), 0))
    er = SUB(qm, cv2.erode((qm > 0.5).astype(np.uint8), np.ones((61, 61), np.uint8)).astype(np.float32))
    core = SUB(qm, er)
    cv.mul(0.8, blur(SUB(er, cv2.erode((er > 0.5).astype(np.uint8), np.ones((21, 21), np.uint8)).astype(np.float32)), 3) * 0.9)
    # cracks and chips
    for pts in ([(420, 150), (440, 210), (420, 250)], [(640, 520), (612, 560), (626, 610)], [(520, 790), (540, 830)]):
        cv.over(C("#23211e"), blur(I(line(pts, 7), qm), 1.5) * 0.75)
    return cv

def icon_start():
    """weathered war banner: dark ash pole with iron spearhead, tattered dark-crimson cloth"""
    cv = Canvas()
    # iron spearhead
    head = poly([(268, 34), (318, 128), (296, 150), (240, 150), (218, 128)])
    # pole
    pole = poly([(242, 140), (294, 140), (292, 960), (244, 960)])
    wt = wood_tex(6, True, 0.03)
    part(cv, pole, grad_lin("#9a8264", "#463626", (240, 140), (300, 960)), outline=12, bevel=0.55, depth=24,
         texture=wt, tex_amt=0.16)
    # binding bands
    for yy in (170, 470):
        bd = I(rrect((234, yy, 302, yy + 26), 4), dilate(pole, 6))
        part(cv, bd, grad_lin("#6a6258", "#2c2824", (234, yy), (302, yy + 26)), outline=6, bevel=0.5, depth=10, shadow=False)
    part(cv, head, grad_stops([(0, "#c9cccb"), (0.45, "#7f8588"), (1, "#3a3e42")], (220, 30), (320, 150)),
         outline=9, bevel=0.55, depth=16)
    cv.mul(0.7, I(line([(268, 44), (268, 146)], 5), head) * 0.8)
    # cloth: tattered fly edge with torn notches and hanging strips
    flag = poly([(294, 176), (520, 170), (820, 186),
                 (804, 236), (826, 262), (792, 300), (812, 330),
                 (770, 352), (790, 396),
                 (742, 404), (752, 470), (716, 430), (700, 500), (672, 446),
                 (640, 486), (612, 440), (560, 470), (520, 446),
                 (410, 456), (294, 466)])
    fb = grad_stops([(0, "#b8503f"), (0.4, "#8c362c"), (0.8, "#5e221c"), (1, "#3a1412")], (300, 170), (820, 480))
    part(cv, flag, fb, outline=11, bevel=0.38, depth=40, spec=0.08, ao=0.4, texture=noise(31, 6, 4), tex_amt=0.08)
    # folds: vertical light/dark bands following the wave
    x, y = grid()
    wave = np.sin((x - 300) / 520 * math.pi * 3.0 + 0.6)
    cv.add("#e0a088", np.clip(wave, 0, 1) * flag * 0.24)
    cv.mul(0.66, np.clip(-wave, 0, 1) * flag * 0.7)
    # faded, sun-bleached patches and dirt
    fade = noise(32, 4, 3)
    cv.add("#a88068", np.clip(fade - 0.55, 0, 1) * flag * 0.5)
    # stitched hem near the pole
    cv.mul(0.7, I(line([(312, 180), (312, 462)], 6), flag) * 0.8)
    # tears
    for pts in ([(600, 176), (612, 240), (596, 290)], [(470, 450), (482, 400), (470, 360)]):
        cv.over(C("#1a0a0a"), blur(I(line(pts, 6), flag), 1.5) * 0.8)
    return cv

def diff_skull(tier):
    cv = Canvas()
    if tier == 1:
        cols = ("#e8e2d2", "#c2bcac", "#6e695e"); glow = "#b8f0c8"
    elif tier == 2:
        cols = ("#e6c874", "#c09a3e", "#6a4e16"); glow = "#ffb02a"
    elif tier == 3:
        cols = ("#d8826c", "#a83a2a", "#561410"); glow = "#ff4a1e"
    else:
        cols = ("#dcc0f4", "#9a58d8", "#4a1e80"); glow = "#8ffff0"
    if tier == 4:
        # aura
        aura = ell((90, 90, 934, 934))
        cv.add("#a040ff", blur(aura, 80) * 0.55)
        cv.add("#d080ff", blur(ell((200, 200, 824, 824)), 40) * 0.35)
        # ornate ring with 8 spikes and small gems
        ring_o = ell((110, 110, 914, 914)); ring_i = ell((160, 160, 864, 864))
        ring = SUB(ring_o, ring_i)
        spikes = []
        for k in range(8):
            a = math.radians(k * 45 - 90)
            c = (512 + 395 * math.cos(a), 512 + 395 * math.sin(a))
            t = (512 + 500 * math.cos(a), 512 + 500 * math.sin(a))
            px, py = -math.sin(a) * 34, math.cos(a) * 34
            spikes.append(poly([(c[0] + px, c[1] + py), t, (c[0] - px, c[1] - py)]))
        rm = U(ring, *spikes)
        rb = grad_stops([(0, "#d8bcf0"), (0.45, "#8e4ccc"), (1, "#3e1870")], (200, 80), (820, 940))
        part(cv, rm, rb, outline=12, bevel=0.65, depth=24, spec=0.5, shadow=True)
        for k in range(4):
            a = math.radians(k * 90 - 45)
            x, y = 512 + 398 * math.cos(a), 512 + 398 * math.sin(a)
            gm = ell((x - 26, y - 26, x + 26, y + 26))
            cv.over(C("#2a0a40"), dilate(gm, 6))
            cv.over(grad_rad("#ffffff", "#ff4fd8", (x - 8, y - 8), 40), gm)
        draw_skull(cv, 512, 520, 0.66, cols, eye_glow=glow, outline=12)
    else:
        sil = draw_skull(cv, 512, 512, 0.98, cols, eye_glow=glow, outline=13)
        # v3b: grittier difficulty skulls - stronger dirt, chips on the rim, deeper cracks
        grime = noise(90 + tier, 7, 4)
        cv.mul(0.62, np.clip(grime - 0.50, 0, 1) * 2.2 * sil * 0.75)
        edge = SUB(sil, cv2.erode((sil > 0.5).astype(np.uint8), np.ones((41, 41), np.uint8)).astype(np.float32))
        chips = np.clip(noise(95 + tier, 30, 2) - 0.62, 0, 1) * 3.0
        cv.mul(0.45, edge * chips * sil * 0.9)
        lower = np.clip((grid()[1] - 560) / 300, 0, 1)
        cv.mul(0.8, lower * sil * 0.6)
        cr = [(372, 176), (398, 240), (378, 290), (404, 330)]
        cv.over(C("#1a120e"), I(line(cr, 8), sil) * 0.7)
        cr = [(700, 560), (676, 610), (694, 660)]
        cv.over(C("#1a120e"), I(line(cr, 7), sil) * 0.6)
    return cv

def marker_v2():
    """weathered dark bronze / blackened iron ring with patina and a dark centre"""
    cv = Canvas()
    cx = cy = 512
    def ring(r0, r1):
        return SUB(ell((cx - r0, cy - r0, cx + r0, cy + r0)), ell((cx - r1, cy - r1, cx + r1, cy + r1)))
    outer = ell((cx - 470, cy - 470, cx + 470, cy + 470))
    cv.over(C("#000000"), blur(shift(outer, 0, 14), 22) * 0.6)
    cv.over(C("#0a0806"), outer)
    br = ring(452, 346)
    x, y = grid()
    ang = np.arctan2(y - cy, x - cx)
    base = grad_stops([(0, "#c2a470"), (0.3, "#8e7040"), (0.6, "#4e3c20"), (1, "#9a7c4a")], (200, 120), (820, 900))
    sheen = 0.5 + 0.5 * np.cos(ang * 2 + 2.2)
    col = base * (0.84 + 0.26 * sheen[..., None])
    # hammered / pitted surface
    col = col * (1 + (noise(91, 10, 3) - 0.5)[..., None] * 0.22)
    col = col * (1 + (noise(92, 60, 2) - 0.5)[..., None] * 0.08)
    mult, sp = shade_bevel(br, depth=40, strength=0.55, smooth=8, spec=0.25)
    col = col * mult[..., None] + sp[..., None]
    cv.over(np.clip(col, 0, 1), br)
    # verdigris patina patches
    pat = np.clip(noise(93, 6, 4) - 0.58, 0, 1) * 2.4
    cv.over(C("#3e5a4c"), np.clip(pat, 0, 1) * br * 0.45)
    # worn nicks on the outer edge
    nk = np.clip(noise(94, 30, 2) - 0.7, 0, 1) * 3
    cv.mul(0.6, np.clip(nk, 0, 1) * ring(452, 430))
    # thin worn rim highlight at outer edge (top-left), muted
    hl = ring(450, 438)
    light_side = np.clip(-(np.cos(ang) * 0.6 + np.sin(ang) * 0.8), 0, 1)
    cv.add("#e6d2a4", hl * light_side * 0.45)
    # inner bevel line
    cv.over(C("#1e1408"), ring(358, 346) * 0.85)
    # inner groove (dark iron)
    gr = ring(346, 322)
    cv.over(grad_lin("#161a1e", "#050608", (300, 200), (760, 860)), gr)
    # centre fill
    inner = ell((cx - 322, cy - 322, cx + 322, cy + 322))
    fill = grad_rad("#161c24", "#06080c", (420, 380), 520)
    fill = fill * (1 + (noise(95, 8, 3) - 0.5)[..., None] * 0.18)
    cv.over(fill, inner)
    ish = SUB(inner, shift(inner, 0, 26))
    cv.over(C("#000000"), blur(ish, 12) * 0.6)
    il = SUB(inner, shift(inner, 0, -14))
    cv.add("#34404c", blur(il, 8) * inner * 0.3)
    return cv

ICONS = dict(battle=icon_battle, elite=icon_elite, chest=icon_chest, shop=icon_shop,
             rest=icon_rest, event=icon_event, boss=icon_boss, start=icon_start)
for t in (1, 2, 3, 4):
    ICONS[f"diff{t}"] = (lambda t=t: diff_skull(t))

LIFT = {"elite": 1.25, "chest": 1.3, "shop": 1.12, "battle": 1.05, "start": 1.3, "rest": 1.08, "event": 1.08, "boss": 1.08}

def lift(img, k, gamma=0.86):
    arr = np.asarray(img).astype(np.float32) / 255.0
    rgb = arr[..., :3]
    rgb = np.clip(rgb * k, 0, 1) ** gamma
    # keep colours muted: no saturation boost
    lum = (rgb * np.array([0.299, 0.587, 0.114], np.float32)).sum(-1, keepdims=True)
    rgb = np.clip(lum + (rgb - lum) * 0.97, 0, 1)
    arr[..., :3] = rgb
    return Image.fromarray((arr * 255 + 0.5).astype(np.uint8), "RGBA")

SAFE = {"start": 0.84, "battle": 0.86, "elite": 0.86, "chest": 0.86, "shop": 0.86, "rest": 0.86,
        "event": 0.84, "boss": 0.86, "diff1": 0.94, "diff2": 0.94, "diff3": 0.94, "diff4": 0.98}

def fit_to_circle(img, max_r, thresh=0.12):
    a = np.asarray(img)[..., 3].astype(np.float32) / 255
    ys, xs = np.nonzero(a > thresh)
    cx = cy = (S - 1) / 2
    r = np.hypot(xs - cx, ys - cy).max()
    k = (max_r * S / 2) / r
    ns = int(round(S * k))
    scaled = img.resize((ns, ns), Image.LANCZOS)
    out = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    off = int(round((S - ns) / 2))
    out.paste(scaled, (off, off), scaled)
    return out

def fit_circle(img, max_r, keep_alpha_outside=False):
    """scale content so its outermost non-transparent pixel lies within radius max_r (fraction of half-size)"""
    a = np.asarray(img)[..., 3].astype(np.float32) / 255
    ys, xs = np.nonzero(a > 0.08)
    cx = cy = S / 2
    r = np.hypot(xs - cx, ys - cy).max()
    target = max_r * S / 2
    k = target / r
    return k

if __name__ == "__main__":
    outdir = sys.argv[1]
    os.makedirs(outdir, exist_ok=True)
    for k, f in ICONS.items():
        im = lift(f().image(), LIFT.get(k, 1.0))
        im = fit_to_circle(im, SAFE[k])
        im.resize((OUT, OUT), Image.LANCZOS).save(f"{outdir}/icon_{k}.png")
        print(k, round(float(fit_circle(im, 1)), 3))
    marker_v2().image().resize((OUT, OUT), Image.LANCZOS).save(f"{outdir}/marker_v2.png")


# ---------------------------------------------------------------- v4 colourful rings
RING_COLS = {
    # node type: (highlight, enamel mid, deep shadow, gem highlight, gem colour)
    "start":  ("#7fe0a8", "#1f9a5a", "#083a22", "#eafff2", "#2fd07a"),
    "battle": ("#8cc0f0", "#2456b0", "#0a1e4a", "#eef6ff", "#3a78e0"),
    "elite":  ("#f08a78", "#b0281e", "#480a08", "#ffe8e0", "#e03a2a"),
    "chest":  ("#ffe08a", "#d09a1e", "#5a3a06", "#fff8dc", "#f0b830"),
    "shop":   ("#6fe0d4", "#128a84", "#063a38", "#e8fffc", "#22c0b4"),
    "rest":   ("#ffc07a", "#d8641a", "#52200a", "#fff0dc", "#f0802a"),
    "event":  ("#9cc8ff", "#2a78d8", "#0c2a5a", "#f0f8ff", "#4a96f0"),
    "boss":   ("#e0485a", "#7a0e22", "#2a040c", "#ffd98a", "#d8a030"),
    "legend": ("#f2d49a", "#b88a3a", "#4a3410", "#fff4dc", "#e0b050"),
}

def marker_v4(kind):
    """painted dark-metal ring with a vivid glossy enamel band and small gems"""
    hi, mid, deep, gh, gc = RING_COLS[kind]
    cv = Canvas()
    cx = cy = 512
    def ring(r0, r1):
        return SUB(ell((cx - r0, cy - r0, cx + r0, cy + r0)), ell((cx - r1, cy - r1, cx + r1, cy + r1)))
    outer = ell((cx - 470, cy - 470, cx + 470, cy + 470))
    cv.over(C("#000000"), blur(shift(outer, 0, 14), 22) * 0.6)
    cv.over(C("#080706"), outer)
    x, y = grid()
    ang = np.arctan2(y - cy, x - cx)
    # dark aged metal base ring (rim)
    br = ring(462, 338)
    mbase = grad_stops([(0, "#8a8074"), (0.35, "#4e4840"), (0.7, "#26221e"), (1, "#5a5248")], (200, 120), (820, 900))
    sheen = 0.5 + 0.5 * np.cos(ang * 2 + 2.2)
    col = mbase * (0.82 + 0.3 * sheen[..., None])
    col = col * (1 + (noise(91, 10, 3) - 0.5)[..., None] * 0.2)
    mult, sp = shade_bevel(br, depth=40, strength=0.6, smooth=8, spec=0.3)
    col = col * mult[..., None] + sp[..., None]
    cv.over(np.clip(col, 0, 1), br)
    # enamel band
    en = ring(444, 356)
    ebase = grad_stops([(0, hi), (0.35, mid), (0.8, deep), (1, mid)], (220, 140), (800, 880))
    ecol = ebase * (0.86 + 0.24 * sheen[..., None])
    ecol = ecol * (1 + (noise(96, 6, 3) - 0.5)[..., None] * 0.14)
    mult, sp = shade_bevel(en, depth=34, strength=0.7, smooth=10, spec=0.55, shininess=14)
    ecol = ecol * mult[..., None] + sp[..., None] * 0.8
    cv.over(np.clip(ecol, 0, 1), en)
    # glossy enamel highlight arc (top-left)
    lit = np.clip(-(np.cos(ang) * 0.6 + np.sin(ang) * 0.8), 0, 1) ** 1.6
    gloss = ring(436, 418)
    cv.add(hi, blur(gloss, 5) * lit * 0.75)
    cv.add("#ffffff", blur(ring(432, 424), 4) * (lit ** 2) * 0.35)
    # thin metal lips on both sides of the enamel
    cv.over(C("#15120f"), ring(356, 346) * 0.9)
    cv.over(C("#15120f"), ring(454, 444) * 0.9)
    lip = ring(462, 454)
    cv.add("#cfc4b0", lip * lit * 0.5)
    # small gems set into the enamel at 4 diagonals
    for k in range(4):
        a = math.radians(k * 90 + 45)
        gx, gy = cx + 400 * math.cos(a), cy + 400 * math.sin(a)
        gm = ell((gx - 24, gy - 24, gx + 24, gy + 24))
        cv.over(C("#0a0806"), dilate(gm, 8))
        cv.over(C("#6e665a"), dilate(gm, 4))
        cv.over(grad_rad(gh, gc, (gx - 8, gy - 8), 40), gm)
        cv.over(C("#ffffff"), ell((gx - 12, gy - 13, gx - 3, gy - 4)) * 0.8)
    # inner groove (dark iron)
    gr = ring(338, 318)
    cv.over(grad_lin("#161a1e", "#050608", (300, 200), (760, 860)), gr)
    # centre fill
    inner = ell((cx - 318, cy - 318, cx + 318, cy + 318))
    fill = grad_rad("#141a22", "#05070a", (420, 380), 520)
    fill = fill * (1 + (noise(95, 8, 3) - 0.5)[..., None] * 0.18)
    cv.over(fill, inner)
    ish = SUB(inner, shift(inner, 0, 26))
    cv.over(C("#000000"), blur(ish, 12) * 0.6)
    # faint coloured bounce light inside from the enamel
    il = SUB(inner, shift(inner, 0, -14))
    cv.add(mid, blur(il, 10) * inner * 0.35)
    return cv
