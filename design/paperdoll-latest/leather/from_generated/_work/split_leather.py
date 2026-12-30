#!/usr/bin/env python3
"""Split the generated leather-set picture into paper-doll leather parts. Pass 3."""
import os
import numpy as np
import cv2
from PIL import Image, ImageDraw

SRC_PIC = "/cursor/stores/user/grok-bot/agents/fcf69608-6632-4a56-9c5a-750a231d3dea/assets/91f3833a490aa00c2dbc0e5136c541e7277005eef9ea19faf0f0464d20d9b592.jpg"
OUT = "/workspace/paperdoll_1228/leather_parts_1230/from_generated/parts"
WORK = "/workspace/paperdoll_1228/leather_parts_1230/from_generated/_work"
os.makedirs(OUT, exist_ok=True)

src = np.array(Image.open(SRC_PIC).convert("RGB"))
hsv = cv2.cvtColor(src, cv2.COLOR_RGB2HSV)
h, s, v = hsv[..., 0].astype(int), hsv[..., 1].astype(int), hsv[..., 2].astype(int)
core = (h >= 3) & (h <= 30) & (s >= 78) & (v <= 235) & (v >= 12)
core[:148, :] = False

k5 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
closed = cv2.morphologyEx(core.astype(np.uint8), cv2.MORPH_CLOSE, k5)
ff = closed.copy()
mask = np.zeros((ff.shape[0] + 2, ff.shape[1] + 2), np.uint8)
cv2.floodFill(ff, mask, (0, 0), 1)
holes = ff == 0
leather = (closed > 0) | holes

gray = cv2.cvtColor(src, cv2.COLOR_RGB2GRAY)
dark = gray < 90
k3 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
dil = cv2.dilate(leather.astype(np.uint8), k3) > 0
leather = leather | (dil & dark)

# Skin is light and only moderately saturated. Do not restore it from holes.
skin = (v > 155) & (s < 70)
leather = leather & ~skin

# Fill only small interior holes (specular highlights), not large skin openings.
inv = (~leather).astype(np.uint8)
n, lab, stats, _ = cv2.connectedComponentsWithStats(inv, 4)
H, W = leather.shape
for i in range(1, n):
    x, y, w, hh, area = stats[i]
    if x == 0 or y == 0 or x + w >= W or y + hh >= H:
        continue
    if area <= 180:
        leather[lab == i] = True

def poly_mask(pts):
    im = Image.new("L", (src.shape[1], src.shape[0]), 0)
    ImageDraw.Draw(im).polygon([(int(x), int(y)) for x, y in pts], fill=255)
    return np.array(im) > 0

def largest_only(mask, min_keep_ratio=0.02):
    n, lab, stats, _ = cv2.connectedComponentsWithStats(mask.astype(np.uint8), 8)
    if n <= 1:
        return mask.astype(bool)
    areas = stats[1:, cv2.CC_STAT_AREA]
    keep = 1 + int(np.argmax(areas))
    return lab == keep

def similarity(src_a, src_b, dst_a, dst_b):
    sa = np.array(src_a, np.float32)
    sb = np.array(src_b, np.float32)
    da = np.array(dst_a, np.float32)
    db = np.array(dst_b, np.float32)
    sv = sb - sa
    dv = db - da
    sn = np.array([-sv[1], sv[0]], np.float32)
    dn = np.array([-dv[1], dv[0]], np.float32)
    src_pts = np.float32([sa, sb, sa + sn])
    dst_pts = np.float32([da, db, da + dn])
    return cv2.getAffineTransform(src_pts, dst_pts)

def scale_about(M, center, sx, sy):
    cx, cy = center
    S = np.array([[sx, 0, cx - sx * cx], [0, sy, cy - sy * cy], [0, 0, 1]], np.float32)
    M3 = np.vstack([M, [0, 0, 1]])
    return (S @ M3)[:2]

def translate(M, dx, dy):
    T = np.array([[1, 0, dx], [0, 1, dy], [0, 0, 1]], np.float32)
    M3 = np.vstack([M, [0, 0, 1]])
    return (T @ M3)[:2]

def warp(rgb, alpha, M):
    rgb_w = cv2.warpAffine(rgb, M, (768, 768), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0))
    a_w = cv2.warpAffine(alpha, M, (768, 768), flags=cv2.INTER_LINEAR, borderValue=0)
    return rgb_w, a_w

def save_rgba(rgb, alpha, path):
    out = np.zeros((768, 768, 4), np.uint8)
    out[..., :3] = rgb
    a = np.clip(alpha, 0, 255).astype(np.uint8)
    # drop nearly transparent fringe
    a[a < 18] = 0
    out[..., 3] = a
    Image.fromarray(out, "RGBA").save(path)

def export(mask, src_a, src_b, dst_a, dst_b, name, sx=1.0, sy=1.0, dx=0.0, dy=0.0, center=None):
    mask = largest_only(mask)
    alpha = mask.astype(np.uint8) * 255
    alpha = cv2.GaussianBlur(alpha, (3, 3), 0.4)
    M = similarity(src_a, src_b, dst_a, dst_b)
    if center is None:
        center = ((dst_a[0] + dst_b[0]) / 2, (dst_a[1] + dst_b[1]) / 2)
    if sx != 1.0 or sy != 1.0:
        M = scale_about(M, center, sx, sy)
    if dx or dy:
        M = translate(M, dx, dy)
    rw, aw = warp(src, alpha, M)
    save_rgba(rw, aw, os.path.join(OUT, name))
    ys, xs = np.where(aw > 18)
    bb = (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())) if len(xs) else None
    print(name, "src", int(mask.sum()), "bbox", bb)
    return M

# --- cuts ---
near_bracer = leather & poly_mask([(348, 268), (416, 262), (418, 396), (350, 400)])
far_bracer = leather & poly_mask([(698, 270), (842, 250), (848, 340), (704, 368)])

jerkin = leather & poly_mask([
    (455, 150), (640, 145), (655, 190), (680, 250), (685, 340),
    (640, 400), (630, 448), (560, 455), (500, 448), (460, 420),
    (448, 330), (445, 230), (450, 175),
])

pelvis = leather & poly_mask([
    (452, 392), (625, 388), (628, 455), (612, 530), (575, 548),
    (540, 520), (515, 535), (475, 520), (452, 470),
])

# left standing trouser leg only (screen-left leg), exclude the other leg and the kicked knee
near_thigh = leather & poly_mask([
    (454, 448), (556, 446), (552, 540), (542, 620), (532, 690),
    (500, 692), (504, 650), (498, 610), (490, 575), (476, 540),
    (466, 510), (452, 486),
])
# drop the kicked knee that overlaps the standing thigh from the left
kick = poly_mask([(430, 560), (478, 568), (492, 590), (500, 620), (504, 660), (496, 710), (430, 710)])
near_thigh = near_thigh & ~kick
# right standing trouser leg
far_thigh = leather & poly_mask([
    (556, 446), (620, 444), (612, 520), (602, 590), (590, 680),
    (546, 684), (544, 620), (550, 540), (554, 490),
])

near_shin = leather & poly_mask([
    (500, 648), (582, 642), (584, 760), (582, 848), (556, 862),
    (516, 858), (506, 790), (502, 700),
])

near_boot = leather & poly_mask([
    (490, 748), (600, 742), (610, 860), (650, 960), (640, 1010),
    (545, 1012), (505, 970), (498, 880), (492, 800),
])

far_boot = leather & poly_mask([
    (228, 468), (338, 450), (368, 500), (350, 558), (290, 562),
    (232, 548), (222, 510),
])

# kicked shin, stop before the standing leg
far_shin = leather & poly_mask([
    (338, 508), (368, 500), (430, 532), (478, 562),
    (498, 600), (484, 630), (450, 620), (392, 592),
    (346, 558), (330, 534),
])

cuts = dict(near_bracer=near_bracer, far_bracer=far_bracer, jerkin=jerkin,
            pelvis=pelvis, near_thigh=near_thigh, far_thigh=far_thigh,
            near_shin=near_shin, near_boot=near_boot, far_boot=far_boot, far_shin=far_shin)
over = src.copy()
cols = {
    "near_bracer": (255, 40, 40), "far_bracer": (40, 40, 255), "jerkin": (255, 140, 0),
    "pelvis": (255, 0, 255), "near_thigh": (255, 220, 0), "far_thigh": (0, 200, 255),
    "near_shin": (180, 140, 0), "near_boot": (120, 60, 0), "far_shin": (0, 180, 80), "far_boot": (0, 80, 40),
}
for name, m in cuts.items():
    print("cut", name, int(m.sum()))
    over[m] = (0.45 * over[m] + 0.55 * np.array(cols[name])).astype(np.uint8)
Image.fromarray(over).save(os.path.join(WORK, "cuts_overlay3.png"))
vis = np.zeros_like(src)
vis[leather] = src[leather]
vis[~leather] = (30, 160, 70)
Image.fromarray(vis).save(os.path.join(WORK, "leather_clean3.png"))

export(jerkin, (560, 168), (535, 438), (376, 140), (394, 308), "leather_jerkin_torso.png", sx=1.04)

# bracer ends mapped onto forearm elbow and wrist so the cuff covers the forearm
export(near_bracer, (382, 276), (388, 388), (278, 228), (244, 322), "leather_bracer_forearm_imgL.png", sx=1.06, sy=1.04)
export(far_bracer, (708, 328), (826, 300), (458, 228), (516, 314), "leather_bracer_forearm_imgR.png")

export(near_thigh, (508, 455), (512, 675), (362, 328), (339, 502), "leather_trousers_thigh_imgL.png", sx=1.22, dx=-4)
export(near_thigh, (508, 455), (512, 675), (427, 330), (429, 502), "leather_trousers_thigh_imgR.png", sx=1.36, dx=-7)

export(near_shin, (540, 655), (546, 845), (339, 496), (322, 664), "leather_trousers_shin_imgL.png", sx=1.06)
export(far_shin, (470, 575), (348, 522), (429, 500), (433, 648), "leather_trousers_shin_imgR.png", sx=1.28, dx=-12)

export(near_boot, (548, 850), (605, 985), (322, 652), (340, 756), "leather_boot_foot_imgL.png", sx=1.14, sy=1.08, dx=2)
export(far_boot, (348, 518), (242, 524), (426, 642), (506, 712), "leather_boot_foot_imgR.png", sx=1.14, sy=1.38, dy=8)

export(pelvis, (538, 405), (530, 525), (392, 304), (392, 368), "leather_trousers_pelvis_briefs.png", sx=1.42, sy=1.02)
print("done")
