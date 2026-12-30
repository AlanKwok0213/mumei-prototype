
import numpy as np, cv2
from PIL import Image
SRC='/workspace/paperdoll_1228/leather_parts_1230/from_generated/pass3_parts/'
PARTS='/workspace/paperdoll_1228/leather_parts_1230/from_generated/parts/'
BODY='/workspace/paperdoll_1228/self_rig_inplace_run/v23/parts/'

def run(ln, bn, sx, dx, dilate=2, save=False):
    L=np.array(Image.open(SRC+ln).convert('RGBA'))
    B=np.array(Image.open(BODY+bn).convert('RGBA'))
    body=(B[:,:,3]>20).astype(np.uint8)
    ys,xs=np.where(body>0)
    cx=float(xs.mean())
    M=np.float32([[sx,0,cx-sx*cx+dx],[0,1,0]])
    S=cv2.warpAffine(L, M, (768,768), flags=cv2.INTER_LINEAR, borderValue=(0,0,0,0))
    k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(dilate*2+1, dilate*2+1))
    allow=cv2.dilate(body,k)>0
    S[:,:,3][~allow]=0
    la=S[:,:,3]>18
    print(ln, 'sx', sx, 'dx', dx, 'unc', int(((body>0)&~la).sum()), 'out', int((la & ~(body>0)).sum()))
    if save:
        Image.fromarray(S).save(PARTS+ln)
    return S

for sx in (1.0, 1.08, 1.15, 1.22):
    for dx in (-4, 0, 4, 8):
        run('leather_trousers_thigh_imgL.png','thigh_imgL_short_knee.png', sx, dx)
for sx in (1.0, 1.08, 1.15):
    for dx in (-6,-3,0,3):
        run('leather_trousers_thigh_imgR.png','thigh_imgR_arc.png', sx, dx)
