#!/usr/bin/env python3
"""Clip thigh leather to the thigh silhouette and fill small uncovered strips
with nearby pixels from the same generated leather piece."""
import os
import numpy as np
import cv2
from PIL import Image

PARTS = "/workspace/paperdoll_1228/leather_parts_1230/from_generated/parts"
BODY = "/workspace/paperdoll_1228/self_rig_inplace_run/v23/parts"

def fit(leather_name, body_name, dilate=2):
    L = np.array(Image.open(os.path.join(PARTS, leather_name)).convert("RGBA"))
    B = np.array(Image.open(os.path.join(BODY, body_name)).convert("RGBA"))
    body = (B[:, :, 3] > 20).astype(np.uint8)
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (dilate * 2 + 1, dilate * 2 + 1))
    allow = cv2.dilate(body, k) > 0
    leather = L[:, :, 3] > 18
    # fill uncovered body from nearest existing leather pixel
    need = (body > 0) & ~leather
    if need.any() and leather.any():
        inv = (~leather).astype(np.uint8)
        dist, labels = cv2.distanceTransformWithLabels(inv, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
        # labels enumerate zero pixels of inv, i.e. leather pixels
        ys, xs = np.where(leather)
        # DIST_LABEL_PIXEL labels are 1-based index into zero pixels in raster order
        lut_y = np.zeros(labels.max() + 1, np.int32)
        lut_x = np.zeros(labels.max() + 1, np.int32)
        lut_y[labels[ys, xs]] = ys
        lut_x[labels[ys, xs]] = xs
        ny = lut_y[labels]
        nx = lut_x[labels]
        L[need] = L[ny[need], nx[need]]
        L[:, :, 3][need] = 255
    # clip overflow
    L[:, :, 3][~allow] = 0
    Image.fromarray(L).save(os.path.join(PARTS, leather_name))
    leather2 = L[:, :, 3] > 18
    print(leather_name, "unc", int(((body > 0) & ~leather2).sum()), "out", int((leather2 & ~allow).sum()))

fit("leather_trousers_thigh_imgL.png", "thigh_imgL_short_knee.png", 2)
fit("leather_trousers_thigh_imgR.png", "thigh_imgR_arc.png", 2)
