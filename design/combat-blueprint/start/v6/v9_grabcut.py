import cv2, numpy as np
from PIL import Image
img = cv2.imread('v7_bg_gen1.jpg')
H,W = img.shape[:2]
mask = np.full((H,W), cv2.GC_PR_BGD, np.uint8)
# definite background: right of x=500, and top area away from knight
mask[:, 520:] = cv2.GC_BGD
mask[:30, :] = cv2.GC_BGD
# probable foreground polygon around knight+cliff
poly = np.array([(0,380),(60,330),(120,300),(170,250),(230,190),(280,140),(300,60),(330,40),(360,60),(370,140),(400,150),(420,190),(440,260),(470,330),(480,420),(470,470),(560,500),(575,560),(570,720),(0,720)], np.int32)
m2 = np.zeros((H,W), np.uint8)
cv2.fillPoly(m2, [poly], 1)
mask[(m2==1) & (mask!=cv2.GC_BGD)] = cv2.GC_PR_FGD
# definite foreground seeds: armour body, helmet, sword, cape interior, cliff interior
fg_polys = [
 [(300,120),(340,130),(330,200),(300,200)],
 [(270,230),(400,230),(410,420),(260,440)],
 [(250,450),(330,460),(320,560),(240,560)],
 [(380,300),(410,300),(400,560),(375,560)],
 [(60,520),(520,520),(540,700),(20,700)],
 [(150,260),(230,250),(240,330),(130,360)],
]
for p in fg_polys:
    cv2.fillPoly(mask, [np.array(p,np.int32)], cv2.GC_FGD)
bgd = np.zeros((1,65), np.float64); fgd = np.zeros((1,65), np.float64)
cv2.grabCut(img, mask, None, bgd, fgd, 6, cv2.GC_INIT_WITH_MASK)
fg = np.where((mask==cv2.GC_FGD)|(mask==cv2.GC_PR_FGD), 255, 0).astype(np.uint8)
cv2.imwrite('v9_knight_mask_raw.png', fg)
vis = img.copy(); vis[fg==0] = (vis[fg==0]*0.3 + np.array([200,0,200])*0.7).astype(np.uint8)
cv2.imwrite('/tmp/gc.png', vis[:, :700])
