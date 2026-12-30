
import os, numpy as np, cv2
from PIL import Image, ImageDraw

SRC_PIC = "/cursor/stores/user/grok-bot/agents/fcf69608-6632-4a56-9c5a-750a231d3dea/assets/91f3833a490aa00c2dbc0e5136c541e7277005eef9ea19faf0f0464d20d9b592.jpg"
src = np.array(Image.open(SRC_PIC).convert("RGB"))
bg = np.median(src[:20,:20].reshape(-1,3), axis=0)
d = np.linalg.norm(src.astype(float)-bg, axis=2)
fg = (d > 16).astype(np.uint8)
fg = cv2.morphologyEx(fg, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(3,3)))

def poly_mask(pts):
    im = Image.new("L", (src.shape[1], src.shape[0]), 0)
    ImageDraw.Draw(im).polygon([(int(x), int(y)) for x, y in pts], fill=255)
    return np.array(im) > 0

def largest_only(mask):
    n, lab, stats, _ = cv2.connectedComponentsWithStats(mask.astype(np.uint8), 8)
    keep = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
    return lab == keep

def similarity(src_a, src_b, dst_a, dst_b):
    sa = np.array(src_a, np.float32); sb = np.array(src_b, np.float32)
    da = np.array(dst_a, np.float32); db = np.array(dst_b, np.float32)
    sv = sb - sa; dv = db - da
    sn = np.array([-sv[1], sv[0]], np.float32)
    dn = np.array([-dv[1], dv[0]], np.float32)
    return cv2.getAffineTransform(np.float32([sa, sb, sa+sn]), np.float32([da, db, da+dn]))

def scale_about(M, center, sx, sy):
    cx, cy = center
    S = np.array([[sx, 0, cx - sx * cx], [0, sy, cy - sy * cy], [0, 0, 1]], np.float32)
    return (S @ np.vstack([M, [0,0,1]]))[:2]

def translate(M, dx, dy):
    T = np.array([[1, 0, dx], [0, 1, dy], [0, 0, 1]], np.float32)
    return (T @ np.vstack([M, [0,0,1]]))[:2]

far_boot = largest_only(fg.astype(bool) & poly_mask([
    (228, 468), (338, 450), (368, 500), (350, 558), (290, 562), (232, 548), (222, 510),
]))
m = far_boot.astype(np.uint8)*255
m = cv2.GaussianBlur(m, (3,3), 0.6)
M = similarity((348, 518), (242, 524), (426, 642), (506, 712))
center = ((426+506)/2, (642+712)/2)
M = scale_about(M, center, 1.14, 1.38)
M = translate(M, 0, 8)
rw = cv2.warpAffine(src, M, (768,768), flags=cv2.INTER_LINEAR, borderValue=(0,0,0))
aw = cv2.warpAffine(m, M, (768,768), flags=cv2.INTER_LINEAR, borderValue=0)
aw[aw < 18] = 0
out = np.dstack([rw, aw])
Image.fromarray(out).save("/workspace/paperdoll_1228/leather_parts_1230/from_generated/_work/farboot_fg_rebuild.png")
ys, xs = np.where(aw>18)
print("bbox", xs.min(), ys.min(), xs.max(), ys.max(), "area", int((aw>18).sum()))
crop = out[ys.min()-6:ys.max()+6, xs.min()-6:xs.max()+6]
bgim = np.zeros(crop.shape[:2]+(3,), np.uint8); bgim[:]=(255,0,255)
al = crop[:,:,3:4]/255.0
prev = (crop[:,:,:3]*al + bgim*(1-al)).astype(np.uint8)
Image.fromarray(prev).resize((prev.shape[1]*2, prev.shape[0]*2), Image.NEAREST).save("/workspace/paperdoll_1228/leather_parts_1230/from_generated/_work/farboot_fg_rebuild_prev.png")
B = np.array(Image.open("/workspace/paperdoll_1228/self_rig_inplace_run/v23/parts/foot_imgR_arc.png").convert("RGBA"))
body = B[:,:,3] > 20
la = aw > 18
print("unc", int((body & ~la).sum()), "out", int((la & ~body).sum()))
