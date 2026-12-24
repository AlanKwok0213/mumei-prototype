
import cv2, numpy as np, sys
from PIL import Image

def cutout(src, dst, alpha_png=None):
    bgr = cv2.imread(src)
    img = bgr.astype(np.float32)
    b, g, r = img[...,0], img[...,1], img[...,2]
    # greenness
    green = g - np.maximum(r, b)
    # background samples
    bg = np.median(np.concatenate([green[:30].ravel(), green[-30:].ravel()]), )
    # alpha from greenness: high greenness -> background
    lo, hi = 25.0, bg*0.75
    a = 1.0 - np.clip((green - lo) / (hi - lo), 0, 1)
    # initial mask for grabcut refinement
    hard_bg = green > hi
    hard_fg = green < lo*0.6
    gc = np.full(green.shape, cv2.GC_PR_BGD, np.uint8)
    gc[a > 0.5] = cv2.GC_PR_FGD
    gc[hard_fg] = cv2.GC_FGD
    gc[hard_bg] = cv2.GC_BGD
    bgd = np.zeros((1,65), np.float64); fgd = np.zeros((1,65), np.float64)
    cv2.grabCut(bgr, gc, None, bgd, fgd, 3, cv2.GC_INIT_WITH_MASK)
    fg = (gc == cv2.GC_FGD) | (gc == cv2.GC_PR_FGD)
    # combine: use colour alpha inside a slightly dilated fg, zero far outside
    fg_d = cv2.dilate(fg.astype(np.uint8), np.ones((5,5), np.uint8)) > 0
    alpha = np.where(fg_d, a, 0)
    alpha = np.where(fg & (a > 0.5), np.maximum(alpha, a), alpha)
    # remove tiny specks
    m = (alpha > 0.5).astype(np.uint8)
    n, lab, stats, _ = cv2.connectedComponentsWithStats(m, 8)
    if n > 1:
        big = 1 + np.argmax(stats[1:, cv2.CC_STAT_AREA])
        keep = lab == big
        keep_d = cv2.dilate(keep.astype(np.uint8), np.ones((3,3),np.uint8)) > 0
        alpha = np.where(keep_d, alpha, 0)
    # despill: limit green channel to max(r,b)+small where spill
    spill = g > np.maximum(r, b)
    g2 = np.where(spill & (alpha < 0.999) | (spill & (green > 8)), np.maximum(r, b) + np.minimum(green*0.15, 6), g)
    out = img.copy(); out[...,1] = g2
    # unmix edge colour from green background for semi-transparent pixels
    bgc = np.median(np.concatenate([img[:30,:30].reshape(-1,3), img[:30,-30:].reshape(-1,3)]), axis=0)
    aa = alpha[...,None]
    edge = (alpha > 0.02) & (alpha < 0.98)
    un = (out - (1-aa)*bgc) / np.maximum(aa, 0.05)
    un = np.clip(un, 0, 255)
    out = np.where(edge[...,None], un, out)
    rgba = np.dstack([out[...,2], out[...,1], out[...,0], alpha*255]).astype(np.uint8)
    im = Image.fromarray(rgba, 'RGBA')
    bbox = im.getchannel('A').point(lambda v: 255 if v > 8 else 0).getbbox()
    im = im.crop(bbox)
    im.save(dst)
    return im

if __name__ == '__main__':
    cutout(sys.argv[1], sys.argv[2])
