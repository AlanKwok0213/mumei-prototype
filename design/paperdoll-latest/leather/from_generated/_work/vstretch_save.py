
import numpy as np, cv2
from PIL import Image
SRC='/workspace/paperdoll_1228/leather_parts_1230/from_generated/pass3_parts/'
PARTS='/workspace/paperdoll_1228/leather_parts_1230/from_generated/parts/'
BODY='/workspace/paperdoll_1228/self_rig_inplace_run/v23/parts/'
# backup current widened thighs
import shutil, os
os.makedirs('/workspace/paperdoll_1228/leather_parts_1230/from_generated/pass4_thighs', exist_ok=True)
for ln in ['leather_trousers_thigh_imgL.png','leather_trousers_thigh_imgR.png']:
    shutil.copy2(PARTS+ln, '/workspace/paperdoll_1228/leather_parts_1230/from_generated/pass4_thighs/'+ln)

def save(ln, bn, sx, sy, dx, dy, dilate=2):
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
    Image.fromarray(S).save(PARTS+ln)
    la=S[:,:,3]>18
    print(ln, 'unc', int(((body>0)&~la).sum()))
    ys,xs=np.where(S[:,:,3]>8)
    crop=S[ys.min()-6:ys.max()+6, xs.min()-6:xs.max()+6]
    bg=np.zeros(crop.shape[:2]+(3,),np.uint8); bg[:]=(255,0,255)
    al=crop[:,:,3:4]/255.0
    out=(crop[:,:,:3]*al+bg*(1-al)).astype(np.uint8)
    Image.fromarray(out).resize((out.shape[1]*2,out.shape[0]*2), Image.NEAREST).save('/workspace/paperdoll_1228/leather_parts_1230/from_generated/_work/vs_'+ln)

save('leather_trousers_thigh_imgL.png','thigh_imgL_short_knee.png', 1.22, 1.12, 4, -6)
save('leather_trousers_thigh_imgR.png','thigh_imgR_arc.png', 1.15, 1.12, -3, 0)
