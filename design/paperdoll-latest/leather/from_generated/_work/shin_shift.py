
import numpy as np, cv2
from PIL import Image
PARTS='/workspace/paperdoll_1228/leather_parts_1230/from_generated/parts/'
BODY='/workspace/paperdoll_1228/self_rig_inplace_run/v23/parts/'
L=np.array(Image.open(PARTS+'leather_trousers_shin_imgR.png').convert('RGBA'))
B=np.array(Image.open(BODY+'shin_imgR_arc.png').convert('RGBA'))
body=B[:,:,3]>20
for dx in range(-24, 16, 4):
  for sx in (1.0, 1.08, 1.16):
    ys,xs=np.where(body)
    cx=float(xs.mean())
    M=np.float32([[sx,0,cx-sx*cx+dx],[0,1,0]])
    S=cv2.warpAffine(L, M, (768,768), flags=cv2.INTER_LINEAR, borderValue=(0,0,0,0))
    la=S[:,:,3]>18
    print('dx',dx,'sx',sx,'unc',int((body&~la).sum()),'out',int((la&~body).sum()))
