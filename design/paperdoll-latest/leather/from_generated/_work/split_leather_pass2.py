#!/usr/bin/env python3
"""Split the generated leather-set picture into paper-doll leather parts."""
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
core = (h >= 3) & (h <= 30) & (s >= 74) & (v <= 230) & (v >= 12)
core[:148, :] = False
core[412:465, 345:430] = False

# close gaps from highlights, then fill interior highlights
k5 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
closed = cv2.morphologyEx(core.astype(np.uint8), cv2.MORPH_CLOSE, k5)
# fill holes
ff = closed.copy()
h_, w_ = ff.shape
mask = np.zeros((h_ + 2, w_ + 2), np.uint8)
cv2.floodFill(ff, mask, (0, 0), 1)
holes = (ff == 0)
leather = (closed > 0) | holes

gray = cv2.cvtColor(src, cv2.COLOR_RGB2GRAY)
dark = gray < 85
k3 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
dil = cv2.dilate(leather.astype(np.uint8), k3) > 0
leather = leather | (dil & dark)

# remove remaining pale skin: light and weakly saturated, not enclosed highlight
pale_skin = (v > 168) & (s < 72)
# only remove pale skin if it is not surrounded by leather; simpler: remove pale skin outside filled core
leather = leather & ~pale_skin
# restore enclosed highlights that are inside the filled leather and not skin-like edges
leather = leather | (holes & (v > 140))

def poly_mask(pts):
    im = Image.new("L", (src.shape[1], src.shape[0]), 0)
    ImageDraw.Draw(im).polygon([(int(x), int(y)) for x, y in pts], fill=255)
    return np.array(im) > 0

def largest(mask, min_area=80):
    n, lab, stats, _ = cv2.connectedComponentsWithStats(mask.astype(np.uint8), 8)
    if n <= 1:
        return mask
    areas = stats[1:, cv2.CC_STAT_AREA]
    keep = 1 + int(np.argmax(areas))
    out = lab == keep
    # also keep other sizable pieces
    for i in range(1, n):
        if i != keep and stats[i, cv2.CC_STAT_AREA] >= min_area:
            out |= lab == i
    return out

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

def warp(rgb, alpha, M):
    rgb_w = cv2.warpAffine(rgb, M, (768, 768), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0))
    a_w = cv2.warpAffine(alpha, M, (768, 768), flags=cv2.INTER_LINEAR, borderValue=0)
    return rgb_w, a_w

def save_rgba(rgb, alpha, path):
    out = np.zeros((768, 768, 4), np.uint8)
    out[..., :3] = rgb
    out[..., 3] = np.clip(alpha, 0, 255).astype(np.uint8)
    Image.fromarray(out, "RGBA").save(path)

def export(mask, src_a, src_b, dst_a, dst_b, name, extra=None):
    mask = largest(mask)
    alpha = mask.astype(np.uint8) * 255
    alpha = cv2.GaussianBlur(alpha, (3, 3), 0.45)
    M = similarity(src_a, src_b, dst_a, dst_b)
    if extra is not None:
        M = extra @ np.vstack([M, [0, 0, 1]])
        M = M[:2]
    rw, aw = warp(src, alpha, M)
    save_rgba(rw, aw, os.path.join(OUT, name))
    print(name, "src pixels", int(mask.sum()))
    return M

# cuts
near_bracer = leather & poly_mask([(345, 245), (430, 240), (432, 408), (345, 412)])
far_bracer = leather & poly_mask([(700, 268), (855, 248), (868, 345), (705, 372)])

jerkin = leather & poly_mask([
    (455, 150), (640, 145), (655, 190), (680, 250), (685, 340),
    (640, 400), (630, 448), (560, 455), (500, 448), (460, 420),
    (448, 330), (445, 230), (450, 175),
])

# trousers waist / pelvis including belt, down through crotch
pelvis = leather & poly_mask([
    (452, 400), (625, 392), (628, 455), (612, 530), (575, 548),
    (540, 520), (515, 535), (475, 520), (452, 470),
])

# standing thigh below belt to knee
near_thigh = leather & poly_mask([
    (455, 448), (620, 445), (612, 530), (600, 610), (585, 690),
    (500, 695), (482, 620), (468, 540), (452, 490),
])

near_shin = leather & poly_mask([
    (488, 640), (590, 630), (592, 760), (590, 850), (560, 870),
    (512, 865), (498, 790), (492, 700),
])

near_boot = leather & poly_mask([
    (490, 748), (600, 742), (610, 860), (650, 960), (640, 1010),
    (545, 1012), (505, 970), (498, 880), (492, 800),
])

# far boot: left end of kicked leg
far_boot = leather & poly_mask([
    (228, 468), (338, 450), (368, 500), (350, 558), (290, 562),
    (232, 548), (222, 510),
])

# far shin: diagonal kicked leg between boot and standing leg
far_shin = leather & poly_mask([
    (330, 500), (360, 488), (430, 530), (500, 575),
    (530, 620), (515, 655), (470, 640), (400, 600),
    (345, 555), (325, 530),
])

cuts = dict(near_bracer=near_bracer, far_bracer=far_bracer, jerkin=jerkin,
            pelvis=pelvis, near_thigh=near_thigh, near_shin=near_shin,
            near_boot=near_boot, far_boot=far_boot, far_shin=far_shin)
over = src.copy()
cols = {
    "near_bracer": (255, 40, 40), "far_bracer": (40, 40, 255), "jerkin": (255, 140, 0),
    "pelvis": (255, 0, 255), "near_thigh": (255, 220, 0), "near_shin": (180, 140, 0),
    "near_boot": (120, 60, 0), "far_shin": (0, 180, 80), "far_boot": (0, 80, 40),
}
for name, m in cuts.items():
    print("cut", name, int(m.sum()))
    over[m] = (0.4 * over[m] + 0.6 * np.array(cols[name])).astype(np.uint8)
Image.fromarray(over).save(os.path.join(WORK, "cuts_overlay2.png"))
vis = np.zeros_like(src)
vis[leather] = src[leather]
vis[~leather] = (30, 160, 70)
Image.fromarray(vis).save(os.path.join(WORK, "leather_clean.png"))

# jerkin: collar center to hem center
export(jerkin, (560, 168), (535, 438), (376, 142), (394, 306), "leather_jerkin_torso.png")

# bracers elbow -> wrist
export(near_bracer, (386, 255), (392, 402), (281, 236), (240, 326), "leather_bracer_forearm_imgL.png")
export(far_bracer, (712, 326), (828, 298), (466, 234), (519, 316), "leather_bracer_forearm_imgR.png")

# thighs hip -> knee. Far thigh uses the same generated standing-thigh leather,
# because the far thigh is hidden behind the standing leg in the source picture.
export(near_thigh, (530, 455), (545, 670), (362, 332), (339, 500), "leather_trousers_thigh_imgL.png")
export(near_thigh, (530, 455), (545, 670), (427, 337), (429, 497), "leather_trousers_thigh_imgR.png")

export(near_shin, (540, 650), (548, 850), (339, 500), (322, 662), "leather_trousers_shin_imgL.png")
# far shin: knee near standing leg -> ankle near boot
export(far_shin, (500, 620), (350, 525), (429, 497), (433, 646), "leather_trousers_shin_imgR.png")

# boots ankle -> toe, scaled up a little via longer destination axis
export(near_boot, (548, 850), (605, 985), (322, 655), (338, 752), "leather_boot_foot_imgL.png")
export(far_boot, (350, 522), (245, 525), (428, 646), (502, 706), "leather_boot_foot_imgR.png")

export(pelvis, (538, 410), (530, 520), (392, 308), (392, 366), "leather_trousers_pelvis_briefs.png")
print("done")
