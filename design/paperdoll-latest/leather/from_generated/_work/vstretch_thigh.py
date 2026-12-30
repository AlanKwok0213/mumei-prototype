
import numpy as np, cv2
from PIL import Image
SRC='/workspace/paperdoll_1228/leather_parts_1230/from_generated/pass3_parts/'
BODY='/workspace/paperdoll_1228/self_rig_inplace_run/v23/parts/'

def trial(ln, bn, sx, sy, dx, dy, dilate=2):
    L=np.array(Image.open(SRC+ln).convert('RGBA'))
    B=np.array(Image.open(BODY+bn).convert('RGBA'))
    body=(B[:,:,3]>20).astype(np.uint8)
    ys,xs=np.where(body>0)
    cx=float(xs.mean()); cy=float(ys.mean())
    M=np.float32([[sx,0,cx-sx*cx+dx],[0,sy,cy-sy*cy+dy]])
    S=cv2.warpAffine(L, M, (768,768), flags=cv2.INTER_LINEAR, borderValue=(0,0,0,0))
    k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(dilate*2+1, dilate*2+1))
    allow=cv2.dilate(body,k)>0
    S[:,:,3][~allow]=0
    la=S[:,:,3]>18
    unc=body.astype(bool)&~la
    # split uncovered into top and bottom
    ymid=(ys.min()+ys.max())/2
    top=int(unc[:int(ymid)].sum()); bot=int(unc[int(ymid):].sum())
    print(ln[-8:], 'sx',sx,'sy',sy,'dx',dx,'dy',dy,'unc',int(unc.sum()),'top',top,'bot',bot,'out',int((la & ~(body>0)).sum()))

for sy in (1.0, 1.06, 1.12, 1.18):
    for dy in (-6, 0, 6):
        trial('leather_trousers_thigh_imgL.png','thigh_imgL_short_knee.png', 1.22, sy, 4, dy)
print('---')
for sy in (1.0, 1.06, 1.12, 1.18):
    for dy in (-6, 0, 6):
        trial('leather_trousers_thigh_imgR.png','thigh_imgR_arc.png', 1.15, sy, -3, dy)
