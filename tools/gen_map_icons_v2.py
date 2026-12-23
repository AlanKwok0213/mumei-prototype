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
def part(cv, mask, base, outline=11, outline_col="#17110c", bevel=0.5, depth=26, spec=0.3,
         texture=None, tex_amt=0.0, shadow_rgb=None, ao=0.35, shadow=True, smooth=9.0):
    """draw an outlined, bevel-shaded painted shape"""
    if shadow:
        sh = blur(shift(dilate(mask, outline), 10, 16), 14)
        cv.over(C("#000000"), sh * 0.45)
    if outline > 0:
        cv.over(C(outline_col), outline_alpha(mask, outline) * 0.96)
    col = base.copy() if base.ndim == 3 else np.broadcast_to(base, (S, S, 3)).copy()
    if texture is not None and tex_amt > 0:
        col = col * (1 + (texture - 0.5)[..., None] * tex_amt * 2)
    mult, sp = shade_bevel(mask, depth=depth, strength=bevel, smooth=smooth, spec=spec)
    col = col * mult[..., None] + sp[..., None]
    if ao > 0:
        col = col * (1 - rim_shadow(mask, 16, ao))[..., None]
    cv.over(np.clip(col, 0, 1), mask)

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
    pom = ell((cx - w * 0.85, guard_y + 196, cx + w * 0.85, guard_y + 196 + w * 1.7))
    out = {"blade": poly(blade), "guard": guard, "grip": grip, "pommel": pom}
    return {k: rot_mask(v, ang, cx, 512) for k, v in out.items()}

def metal_blade(cv, mask, ang, cx=512, w=52, tint=("#fbfdff", "#b9cbe0", "#6d829c")):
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
    cv.add("#ffffff", ridge * mask * 0.55)
    # edge glints
    edge = np.clip(1 - np.abs(np.abs(t) - 0.9) / 0.12, 0, 1)
    cv.add("#dfeaff", edge * mask * 0.25)

def gold(cv, mask, outline=11, light="#fff1b8", mid="#e2ad45", dark="#8a5a16", bevel=0.55):
    base = grad_lin(light, dark, (300, 200), (760, 860))
    base = lerp(base, np.broadcast_to(C(mid), (S, S, 3)), 0.35)
    part(cv, mask, base, outline=outline, bevel=bevel, depth=22, spec=0.45)

# ================================================================ ICONS
def icon_battle():
    cv = Canvas()
    for ang in (-40, 40):
        p = sword_parts(ang)
        # grip (leather, wrapped)
        part(cv, p["grip"], grad_lin("#8a4a2a", "#3e1e10", (380, 300), (700, 800)), outline=11, bevel=0.45, depth=16)
        a = math.radians(ang)
        for k in range(5):
            yy = 712 + k * 32
            pts = rot_pts([(470, yy), (556, yy + 16)], ang)
            cv.over(C("#2a140a"), I(line(pts, 9), p["grip"]) * 0.7)
            pts2 = rot_pts([(470, yy - 6), (556, yy + 10)], ang)
            cv.over(C("#c07a4a"), I(line(pts2, 4), p["grip"]) * 0.45)
        metal_blade(cv, p["blade"], ang)
        # fuller groove
        cx = 512
        f = rot_pts([(cx - 7, 250), (cx + 7, 250), (cx + 6, 640), (cx - 6, 640)], ang)
        fm = I(poly(f), p["blade"])
        cv.mul(0.72, blur(fm, 2))
        cv.add("#ffffff", blur(shift(fm, -6, 0), 2) * p["blade"] * 0.25)
        gold(cv, p["guard"])
        gold(cv, p["pommel"])
    return cv

def skull_shape(cx, cy, sc, horns=False, jaw=True):
    def P(x, y): return (cx + (x - 512) * sc, cy + (y - 512) * sc)
    def E(x0, y0, x1, y1):
        a = P(x0, y0); b = P(x1, y1); return (a[0], a[1], b[0], b[1])
    parts = [ell(E(190, 170, 834, 740))]
    if jaw:
        parts.append(poly([P(*p) for p in [(300, 560), (724, 560), (700, 800), (640, 880), (384, 880), (324, 800)]]))
    if horns:
        for sgn in (-1, 1):
            pts = [(512 + sgn * 230, 330), (512 + sgn * 380, 230), (512 + sgn * 440, 60),
                   (512 + sgn * 470, 120), (512 + sgn * 420, 290), (512 + sgn * 300, 400)]
            parts.append(poly([P(*p) for p in pts]))
    return U(*parts), P, E

def draw_skull(cv, cx, cy, sc, bone_cols, eye_glow=None, horns=False, outline=12, cracks=True, teeth_dark="#1a1210"):
    sil, P, E = skull_shape(cx, cy, sc, horns=horns)
    base = grad_rad(bone_cols[0], bone_cols[2], P(400, 330), 620 * sc, 1.1)
    base = lerp(base, np.broadcast_to(C(bone_cols[1]), (S, S, 3)), 0.3)
    part(cv, sil, base, outline=outline, bevel=0.55, depth=60 * sc, spec=0.18, texture=noise(5, 6), tex_amt=0.05, ao=0.4)
    # cheek shading
    for sgn in (-1, 1):
        xa, xb = sorted([512 + sgn * 190, 512 + sgn * 300]); ch = ell(E(xa, 520, xb, 680))
        cv.mul(0.82, blur(I(ch, sil), 20) * 0.8)
    # eye sockets: rounded, tilted outward, with a heavy brow ridge above
    for sgn in (-1, 1):
        ex = 512 + sgn * 128
        sockpts = [(ex - 100, 430), (ex - 60, 404), (ex + 70, 414), (ex + 100, 450), (ex + 86, 530),
                   (ex + 40, 570), (ex - 40, 572), (ex - 92, 530)]
        sock = poly([P(*p) for p in sockpts])
        brow = line([P(ex - 120, 392), P(ex + 110, 384)], 26 * sc) if sgn > 0 else line([P(ex + 120, 392), P(ex - 110, 384)], 26 * sc)
        cv.mul(0.7, blur(I(brow, sil), 8) * 0.8)
        cv.over(C("#0c0808"), blur(sock, 2))
        cv.over(C(bone_cols[0]), blur(SUB(shift(sock, 0, 12 * sc), sock), 3) * sil * 0.4)
        cv.over(C("#000000"), blur(SUB(sock, shift(sock, 0, 14 * sc)), 4) * sock * 0.6)
        if eye_glow:
            g = ell(E(ex - 50, 440, ex + 50, 540))
            cv.add(eye_glow, blur(g, 30 * sc) * 0.9)
            cv.over(C(eye_glow), g)
            cv.over(C("#ffffff"), ell(E(ex - 20, 466, ex + 14, 500)) * 0.85)
    # nose
    nose = poly([P(*p) for p in [(512, 590), (462, 690), (512, 712), (562, 690)]])
    cv.over(C(teeth_dark), blur(nose, 2))
    # teeth
    jaw_line = line([P(360, 740), P(664, 740)], 12 * sc)
    cv.over(C(teeth_dark), I(jaw_line, sil) * 0.9)
    for x in (436, 512, 588):
        cv.over(C(teeth_dark), I(line([P(x, 736), P(x, 880)], 11 * sc), sil) * 0.9)
    if cracks:
        cr = [P(600, 210), P(580, 280), P(610, 320), P(590, 370)]
        cv.over(C(bone_cols[2]), I(line(cr, 7 * sc), sil) * 0.55)
    return sil

BONE = ("#fbf6e6", "#e2d6b8", "#9c8c6c")

def icon_elite():
    """horned iron war helm with glowing red eye slit and a crest"""
    cv = Canvas()
    cx = 512
    # horns
    horns = []
    for sgn in (-1, 1):
        pts = [(cx + sgn * 190, 440), (cx + sgn * 390, 350), (cx + sgn * 470, 50),
               (cx + sgn * 505, 130), (cx + sgn * 450, 400), (cx + sgn * 300, 530)]
        horns.append(poly(pts))
    hm = U(*horns)
    hbase = grad_lin("#fff6dc", "#a08858", (300, 60), (760, 540))
    part(cv, hm, hbase, outline=12, bevel=0.6, depth=40, spec=0.25)
    # horn ridges
    for sgn in (-1, 1):
        for k in range(4):
            t = 0.2 + k * 0.18
            x0 = cx + sgn * (230 + 150 * t); y0 = 400 - 250 * t
            seg = line([(x0 - sgn * 40, y0 + 30), (x0 + sgn * 50, y0 - 10)], 9)
            cv.mul(0.7, I(seg, hm) * 0.8)
    # crest on top
    crest = poly([(cx - 60, 250), (cx - 30, 110), (cx + 30, 110), (cx + 60, 250)])
    # helmet dome + face
    dome = ell((256, 210, 768, 760))
    face = poly([(268, 470), (756, 470), (726, 820), (636, 930), (388, 930), (298, 820)])
    helm = U(dome, face)
    steel = grad_stops([(0, "#f6faff"), (0.35, "#bdccdd"), (0.7, "#7e8fa6"), (1, "#4a586c")], (300, 180), (760, 940))
    part(cv, helm, steel, outline=12, bevel=0.55, depth=70, spec=0.35, texture=noise(3, 5), tex_amt=0.04)
    # crown ridge
    ridge = poly([(cx - 34, 214), (cx + 34, 214), (cx + 26, 470), (cx - 26, 470)])
    part(cv, ridge, grad_lin("#f4f8ff", "#6d7d92", (470, 200), (560, 480)), outline=7, bevel=0.5, depth=16, shadow=False)
    # brow band
    brow = poly([(252, 440), (772, 440), (764, 520), (260, 520)])
    brow = I(brow, dilate(helm, 0))
    gold(cv, brow, outline=8)
    # eye slit
    slit = poly([(292, 560), (732, 560), (712, 640), (560, 640), (512, 604), (464, 640), (312, 640)])
    cv.over(C("#0a0606"), dilate(slit, 8))
    cv.over(C("#1a0806"), slit)
    cv.add("#ff4a20", blur(slit, 30) * 1.3)
    glow = poly([(320, 582), (704, 582), (690, 620), (560, 620), (512, 592), (464, 620), (334, 620)])
    cv.over(C("#ff5a2a"), glow)
    cv.add("#ffd27a", blur(glow, 6) * 0.6)
    # nose guard
    ng = poly([(cx - 26, 520), (cx + 26, 520), (cx + 20, 800), (cx, 830), (cx - 20, 800)])
    part(cv, ng, grad_lin("#eef4fb", "#5a6a80", (480, 520), (550, 830)), outline=8, bevel=0.5, depth=14, shadow=False)
    # cheek rivets
    for (x, y) in ((330, 720), (694, 720), (370, 820), (654, 820), (300, 480), (724, 480)):
        rv = ell((x - 16, y - 16, x + 16, y + 16))
        gold(cv, rv, outline=5, bevel=0.7)
    # breath holes
    for sgn in (-1, 1):
        for k in range(3):
            x = cx + sgn * (70 + k * 0); y = 720 + k * 50
            cv.over(C("#0c0e12"), ell((x - 11, y - 11, x + 11, y + 11)))
    return cv

def crown_mask(cx, top, w, h, base_y):
    pts = [(cx - w, base_y), (cx - w * 1.05, top + h * 0.25), (cx - w * 0.5, top + h * 0.62),
           (cx, top), (cx + w * 0.5, top + h * 0.62), (cx + w * 1.05, top + h * 0.25), (cx + w, base_y)]
    return poly(pts)

def icon_boss():
    cv = Canvas()
    # dark red aura behind
    aura = ell((150, 150, 874, 900))
    cv.over(C("#6a0e14"), blur(aura, 70) * 0.0)
    # crown
    cm = crown_mask(512, 60, 300, 330, 420)
    band = rrect((190, 360, 834, 480), 26)
    csil = U(cm, band)
    gbase = grad_stops([(0, "#fff4c0"), (0.4, "#f0c25a"), (0.75, "#b9822a"), (1, "#6e4810")], (300, 60), (760, 480))
    part(cv, csil, gbase, outline=13, bevel=0.6, depth=40, spec=0.5, texture=noise(8, 5), tex_amt=0.04)
    # crown panel lines
    for sgn in (-1, 1):
        cv.mul(0.75, I(line([(512 + sgn * 150, 250), (512 + sgn * 150, 360)], 8), cm) * 0.8)
    # band rim lines
    cv.mul(0.7, I(line([(200, 380), (824, 380)], 7), band) * 0.7)
    cv.add("#fff6d0", I(line([(210, 372), (814, 372)], 4), band) * 0.5)
    # gems
    for (x, y, col, r) in ((512, 424, "#e0203a", 40), (330, 424, "#2f6fe0", 30), (694, 424, "#2f6fe0", 30)):
        gm = ell((x - r, y - r, x + r, y + r))
        cv.over(C("#3a2a08"), dilate(gm, 8))
        cv.over(grad_rad("#ffffff", col, (x - r * 0.3, y - r * 0.3), r * 1.6), gm)
        cv.add(col, blur(gm, 18) * 0.55)
        cv.over(C("#ffffff"), ell((x - r * 0.55, y - r * 0.6, x - r * 0.1, y - r * 0.2)) * 0.9)
    for (x, y, col) in ((512, 92, "#e0203a"), (196, 176, "#2fae6a"), (828, 176, "#2fae6a")):
        r = 26
        gm = ell((x - r, y - r, x + r, y + r))
        cv.over(C("#3a2a08"), dilate(gm, 7))
        cv.over(grad_rad("#ffffff", col, (x - 8, y - 8), r * 1.6), gm)
    # skull
    draw_skull(cv, 512, 600, 0.80, ("#f4ecd6", "#d8c9a6", "#8e7c5c"), eye_glow="#ff3b22")
    return cv

def wood_tex(seed=2, vertical=False, freq=0.045):
    x, y = grid()
    n = noise(seed, 4, 4)
    a = x if vertical else y
    b = y if vertical else x
    grain = 0.5 + 0.5 * np.sin(a * freq * 2 * math.pi + n * 9 + np.sin(b * 0.006) * 2.0)
    fine = 0.5 + 0.5 * np.sin(a * freq * 6 * math.pi + n * 14)
    return np.clip(0.55 * grain + 0.25 * fine + 0.2 * n, 0, 1)

def icon_chest():
    cv = Canvas()
    lid = Image.new("L", (S * SS, S * SS), 0)
    ImageDraw.Draw(lid).pieslice([v * SS for v in (130, 150, 894, 640)], 180, 360, fill=255)
    lid = _fin(lid)
    body = rrect((130, 395, 894, 880), 18)
    sil = U(lid, body)
    wt = wood_tex(2, False, 0.012)
    base = grad_lin("#dc9a58", "#7e4822", (300, 160), (760, 880))
    part(cv, sil, base, outline=13, bevel=0.45, depth=50, spec=0.12, texture=wt, tex_amt=0.16, ao=0.4)
    # plank seams
    for yy in (560, 720):
        seam = I(line([(140, yy), (884, yy)], 9), body)
        cv.mul(0.55, seam)
        cv.add("#f0b878", I(line([(140, yy + 8), (884, yy + 8)], 4), body) * 0.35)
    # lid planks (curved seams) - simple arcs
    for rr in (0,):
        pass
    # iron/gold bands
    for x0 in (230, 720):
        band = I(rrect((x0, 170, x0 + 76, 880), 6), sil)
        gold(cv, band, outline=8, bevel=0.6)
        for yy in (250, 470, 640, 810):
            rv = ell((x0 + 26, yy - 12, x0 + 50, yy + 12))
            cv.over(C("#6a4810"), dilate(I(rv, band), 3))
            cv.over(grad_rad("#fff6cc", "#b8862e", (x0 + 34, yy - 4), 16), I(rv, band))
    # rim between lid and body
    rim = I(rrect((118, 380, 906, 440), 14), dilate(sil, 0))
    gold(cv, rim, outline=9, bevel=0.6)
    # lock plate
    lp = rrect((436, 370, 588, 580), 30)
    gold(cv, lp, outline=10, bevel=0.65)
    kh = U(ell((490, 430, 534, 474)), poly([(500, 460), (524, 460), (534, 530), (490, 530)]))
    cv.over(C("#1c1008"), kh)
    # lid top highlight
    hl = blur(I(ell((230, 190, 640, 330)), lid), 18)
    cv.add("#ffd9a0", hl * 0.22)
    return cv

def icon_shop():
    cv = Canvas()
    # coins behind, peeking out of the top
    bag = ell((150, 330, 874, 960))
    neck = poly([(370, 400), (340, 250), (684, 250), (654, 400)])
    lip = ell((316, 200, 708, 310))
    sil = U(bag, neck, lip)
    sack_tex = noise(12, 5, 4)
    base = grad_rad("#ecbe80", "#855530", (400, 520), 640, 1.2)
    part(cv, sil, base, outline=13, bevel=0.55, depth=80, spec=0.12, texture=sack_tex, tex_amt=0.07, ao=0.42)
    # cloth folds
    for pts in ([(392, 270), (420, 400)], [(632, 270), (604, 400)], [(250, 600), (300, 820)], [(780, 600), (730, 830)]):
        cv.mul(0.72, blur(I(line(pts, 12), sil), 4) * 0.8)
        cv.add("#f0c890", blur(I(line([(p[0] + 12, p[1]) for p in pts], 6), sil), 3) * 0.3)
    # coins spilling out of the mouth, in front of the neck
    for (x, y, r) in ((420, 236, 80), (590, 206, 88), (690, 300, 66)):
        cm = ell((x - r, y - r, x + r, y + r))
        gold(cv, cm, outline=10, bevel=0.6)
        rim = SUB(ell((x - r * 0.76, y - r * 0.76, x + r * 0.76, y + r * 0.76)), ell((x - r * 0.64, y - r * 0.64, x + r * 0.64, y + r * 0.64)))
        cv.mul(0.74, rim)
        cv.add("#fff8d0", blur(ell((x - r * 0.55, y - r * 0.62, x - r * 0.15, y - r * 0.25)), 6) * 0.55)
    # rope tie
    rope = I(rrect((352, 372, 672, 432), 22), sil)
    part(cv, rope, grad_lin("#d8483a", "#6e1814", (360, 370), (660, 440)), outline=8, bevel=0.6, depth=18, shadow=False)
    for k in range(6):
        xx = 380 + k * 50
        cv.mul(0.7, I(line([(xx, 376), (xx + 18, 430)], 6), rope) * 0.8)
    # knot + hanging cord ends
    knot = ell((470, 380, 554, 444))
    part(cv, knot, grad_lin("#e25a48", "#7a1e18", (480, 380), (550, 444)), outline=7, bevel=0.6, depth=16, shadow=False)
    # coin emblem on the bag
    ex, ey, er = 512, 670, 150
    cm = ell((ex - er, ey - er, ex + er, ey + er))
    gold(cv, cm, outline=11, bevel=0.6)
    ring = SUB(ell((ex - er * 0.78, ey - er * 0.78, ex + er * 0.78, ey + er * 0.78)), ell((ex - er * 0.66, ey - er * 0.66, ex + er * 0.66, ey + er * 0.66)))
    cv.mul(0.72, ring)
    sq = rrect((ex - 42, ey - 42, ex + 42, ey + 42), 8)
    cv.over(C("#5a3a0c"), sq)
    cv.over(C("#c9963a"), rrect((ex - 30, ey - 30, ex + 30, ey + 30), 5) * 0.6)
    return cv

def flame_mask(pts):
    return poly(pts)

def icon_rest():
    cv = Canvas()
    # warm glow behind
    glow = ell((230, 120, 794, 860))
    cv.add("#ff7a20", blur(glow, 90) * 0.35)
    # back log (horizontal)
    lg = rrect((150, 760, 874, 870), 50)
    lg = rot_mask(lg, -6)
    wt = wood_tex(4, True, 0.02)
    part(cv, lg, grad_lin("#a86a38", "#4e2c14", (200, 750), (800, 880)), outline=12, bevel=0.5, depth=40, texture=wt, tex_amt=0.14)
    # flames
    outer = [(512, 60), (600, 200), (640, 300), (720, 250), (770, 330), (790, 470), (740, 640),
             (640, 760), (512, 800), (384, 760), (284, 640), (234, 470), (254, 330), (304, 250), (384, 300), (424, 200)]
    fm = poly(outer)
    fbase = grad_stops([(0, "#fff3a0"), (0.35, "#ffb43a"), (0.7, "#f2641e"), (1, "#b8260e")], (512, 60), (512, 800))
    # outline dark red
    cv.over(C("#000000"), blur(shift(dilate(fm, 10), 8, 14), 14) * 0.4)
    cv.over(C("#5a1408"), dilate(fm, 11) * 0.95)
    col = fbase * (1 + (noise(9, 5) - 0.5)[..., None] * 0.12)
    mult, sp = shade_bevel(fm, depth=50, strength=0.35, spec=0.0)
    cv.over(np.clip(col * mult[..., None], 0, 1), fm)
    cv.add("#ff9a30", blur(fm, 20) * fm * 0.25)
    # mid flame
    mid = poly([(512, 250), (600, 400), (640, 520), (610, 660), (512, 740), (414, 660), (384, 520), (424, 400)])
    cv.over(grad_stops([(0, "#fff7c8"), (0.5, "#ffd45a"), (1, "#ff9a2a")], (512, 250), (512, 740)), mid)
    # inner flame
    inn = poly([(512, 430), (560, 540), (570, 630), (512, 710), (454, 630), (464, 540)])
    cv.over(grad_lin("#ffffff", "#ffe89a", (512, 430), (512, 710)), inn)
    cv.add("#fff2b0", blur(inn, 30) * 0.5)
    # front logs crossed
    for ang in (-24, 24):
        l = rot_mask(rrect((140, 800, 884, 910), 52), ang, 512, 855)
        part(cv, l, grad_lin("#b4743e", "#4a2810", (200, 790), (820, 920)), outline=12, bevel=0.55, depth=40, texture=wt, tex_amt=0.14)
        # log end rings on the outer ends
    for (ex, ey, ang) in ((196, 905, -24), (828, 905, 24)):
        pass
    # embers
    for (x, y, r) in ((300, 200, 12), (720, 170, 10), (660, 110, 8), (380, 120, 9)):
        cv.add("#ffb040", blur(ell((x - r, y - r, x + r, y + r)), 6) * 0.9)
    return cv

def icon_event():
    cv = Canvas()
    # question mark built from arc + stem + dot
    hook = arc((262, 110, 762, 610), 160, 380, 150)
    stem = U(line([(716, 470), (600, 600)], 150), line([(600, 600), (524, 660)], 146), line([(524, 660), (512, 740)], 140))
    dot = ell((512 - 86, 820 - 86, 512 + 86, 820 + 86))
    qm = U(hook, stem, dot)
    # subtle glow
    cv.add("#b080ff", blur(qm, 60) * 0.35)
    base = grad_stops([(0, "#fff4c8"), (0.35, "#f3cf72"), (0.7, "#c8922f"), (1, "#7a5212")], (300, 100), (760, 920))
    part(cv, qm, base, outline=14, bevel=0.7, depth=60, spec=0.55, ao=0.35)
    # inner engraved line highlight
    return cv

def icon_start():
    cv = Canvas()
    # pole
    pole = rrect((236, 120, 300, 950), 30)
    knob = ell((214, 60, 322, 168))
    psil = U(pole, knob)
    wt = wood_tex(6, True, 0.03)
    part(cv, psil, grad_lin("#c8965a", "#5e3a1a", (220, 60), (320, 950)), outline=12, bevel=0.6, depth=26, texture=wt, tex_amt=0.12)
    gold(cv, knob, outline=10, bevel=0.7)
    # flag cloth with waving fly edge
    flag = poly([(300, 150), (560, 150), (850, 170), (790, 250), (850, 330), (800, 420), (850, 500), (560, 490), (300, 490)])
    fb = grad_stops([(0, "#8ff0b8"), (0.4, "#3fbf80"), (0.8, "#1d7d52"), (1, "#0f4e34")], (300, 150), (850, 500))
    part(cv, flag, fb, outline=12, bevel=0.4, depth=40, spec=0.15, ao=0.35)
    # folds: vertical light/dark bands following wave
    x, y = grid()
    wave = np.sin((x - 300) / 550 * math.pi * 3.0)
    cv.add("#d8ffe8", np.clip(wave, 0, 1) * flag * 0.28)
    cv.mul(0.62, np.clip(-wave, 0, 1) * flag * 0.7)
    # gold trim on top and bottom edges
    trim_t = I(poly([(300, 150), (560, 150), (850, 170), (842, 196), (560, 178), (300, 178)]), flag)
    return cv

# ---------------------------------------------------------------- difficulty skulls
def diff_skull(tier):
    cv = Canvas()
    if tier == 1:
        cols = ("#fbf8ee", "#e0dccf", "#8f8a7c"); glow = None
    elif tier == 2:
        cols = ("#fff0b0", "#f0c454", "#9a6816"); glow = None
    elif tier == 3:
        cols = ("#ffb09a", "#e8503a", "#7e1a12"); glow = None
    else:
        cols = ("#f4dcff", "#c27af0", "#6a2aa8"); glow = "#7dffe8"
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
        rb = grad_stops([(0, "#f6e4ff"), (0.45, "#c88cf4"), (1, "#6a2aa6")], (200, 80), (820, 940))
        part(cv, rm, rb, outline=12, bevel=0.65, depth=24, spec=0.5, shadow=True)
        for k in range(4):
            a = math.radians(k * 90 - 45)
            x, y = 512 + 398 * math.cos(a), 512 + 398 * math.sin(a)
            gm = ell((x - 26, y - 26, x + 26, y + 26))
            cv.over(C("#2a0a40"), dilate(gm, 6))
            cv.over(grad_rad("#ffffff", "#ff4fd8", (x - 8, y - 8), 40), gm)
        draw_skull(cv, 512, 520, 0.66, cols, eye_glow=glow, outline=12)
    else:
        draw_skull(cv, 512, 512, 0.98, cols, eye_glow=None, outline=13)
    return cv

def marker_v2():
    """bronze/steel medallion ring with dark centre"""
    cv = Canvas()
    cx = cy = 512
    def ring(r0, r1):
        return SUB(ell((cx - r0, cy - r0, cx + r0, cy + r0)), ell((cx - r1, cy - r1, cx + r1, cy + r1)))
    outer = ell((cx - 470, cy - 470, cx + 470, cy + 470))
    # drop shadow
    cv.over(C("#000000"), blur(shift(outer, 0, 14), 22) * 0.55)
    # outer dark rim
    cv.over(C("#120c06"), outer)
    # bronze ring
    br = ring(452, 346)
    x, y = grid()
    ang = np.arctan2(y - cy, x - cx)
    base = grad_stops([(0, "#fff0bc"), (0.3, "#d8a64e"), (0.6, "#8a5c1e"), (1, "#e6bc66")], (200, 120), (820, 900))
    # angular sheen
    sheen = 0.5 + 0.5 * np.cos(ang * 2 + 2.2)
    col = base * (0.82 + 0.3 * sheen[..., None])
    mult, sp = shade_bevel(br, depth=40, strength=0.6, smooth=8, spec=0.45)
    col = col * mult[..., None] + sp[..., None]
    cv.over(np.clip(col, 0, 1), br)
    # inner dark rim line and outer edge line
    cv.over(C("#2a1a08"), ring(452, 440) * 0.0)
    # thin bright rim highlight at outer edge (top-left)
    hl = ring(450, 436)
    light_side = np.clip(-(np.cos(ang) * 0.6 + np.sin(ang) * 0.8), 0, 1)
    cv.add("#fff6d8", hl * light_side * 0.7)
    # inner bevel line
    cv.over(C("#3a2408"), ring(358, 346) * 0.8)
    # inner groove (dark steel)
    gr = ring(346, 322)
    cv.over(grad_lin("#1a2028", "#05070a", (300, 200), (760, 860)), gr)
    # centre fill
    inner = ell((cx - 322, cy - 322, cx + 322, cy + 322))
    fill = grad_rad("#1c2634", "#070a10", (420, 380), 520)
    cv.over(fill, inner)
    # inner shadow at top of centre (depth)
    ish = SUB(inner, shift(inner, 0, 26))
    cv.over(C("#000000"), blur(ish, 12) * 0.55)
    # subtle inner rim light bottom
    il = SUB(inner, shift(inner, 0, -14))
    cv.add("#3a5068", blur(il, 8) * inner * 0.35)
    return cv

ICONS = dict(battle=icon_battle, elite=icon_elite, chest=icon_chest, shop=icon_shop,
             rest=icon_rest, event=icon_event, boss=icon_boss, start=icon_start)
for t in (1, 2, 3, 4):
    ICONS[f"diff{t}"] = (lambda t=t: diff_skull(t))

LIFT = {"elite": 1.12, "chest": 1.08, "shop": 1.06, "battle": 1.05, "start": 1.05}

def lift(img, k, gamma=0.92):
    arr = np.asarray(img).astype(np.float32) / 255.0
    rgb = arr[..., :3]
    rgb = np.clip(rgb * k, 0, 1) ** gamma
    # gentle saturation boost
    lum = (rgb * np.array([0.299, 0.587, 0.114], np.float32)).sum(-1, keepdims=True)
    rgb = np.clip(lum + (rgb - lum) * 1.08, 0, 1)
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
