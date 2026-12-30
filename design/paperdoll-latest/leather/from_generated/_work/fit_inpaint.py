#!/usr/bin/env python3
import os
import numpy as np
import cv2
from PIL import Image

SRC = "/workspace/paperdoll_1228/leather_parts_1230/from_generated/pass3_parts"
PARTS = "/workspace/paperdoll_1228/leather_parts_1230/from_generated/parts"
BODY = "/workspace/paperdoll_1228/self_rig_inplace_run/v23/parts"

def fit(leather_name, body_name, dilate=2):
    L = np.array(Image.open(os.path.join(SRC, leather_name)).convert("RGBA"))
    B = np.array(Image.open(os.path.join(BODY, body_name)).convert("RGBA"))
    body = (B[:, :, 3] > 20).astype(np.uint8)
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (dilate * 2 + 1, dilate * 2 + 1))
    allow = cv2.dilate(body, k) > 0
    leather = L[:, :, 3] > 18
    need = ((body > 0) & ~leather).astype(np.uint8) * 255
    rgb = L[:, :, :3].copy()
    if need.any():
        filled = cv2.inpaint(rgb, need, 4, cv2.INPAINT_TELEA)
        rgb[need > 0] = filled[need > 0]
        L[:, :, :3] = rgb
        L[:, :, 3][need > 0] = 255
    L[:, :, 3][~allow] = 0
    Image.fromarray(L).save(os.path.join(PARTS, leather_name))
    leather2 = L[:, :, 3] > 18
    print(leather_name, "unc", int(((body > 0) & ~leather2).sum()), "out", int((leather2 & ~(body > 0)).sum()))

fit("leather_trousers_thigh_imgL.png", "thigh_imgL_short_knee.png", 2)
fit("leather_trousers_thigh_imgR.png", "thigh_imgR_arc.png", 2)
