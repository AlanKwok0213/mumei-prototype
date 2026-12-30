
import numpy as np, cv2
from PIL import Image
PARTS='/workspace/paperdoll_1228/leather_parts_1230/from_generated/parts/'
BODY='/workspace/paperdoll_1228/self_rig_inplace_run/v23/parts/'
L=np.array(Image.open(PARTS+'leather_trousers_shin_imgR.png').convert('RGBA'))
B=np.array(Image.open(BODY+'shin_imgR_arc.png').convert('RGBA'))
body=(B[:,:,3]>20).astype(np.uint8)
for d in (3,5,8):
    k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(d*2+1,d*2+1))
    allow=cv2.dilate(body,k)>0
    S=L.copy(); S[:,:,3][~allow]=0
    ys,xs=np.where(S[:,:,3]>8)
    crop=S[ys.min()-8:ys.max()+8, xs.min()-8:xs.max()+8]
    bg=np.zeros(crop.shape[:2]+(3,),np.uint8); bg[:]=(255,0,255)
    al=crop[:,:,3:4]/255.0
    out=(crop[:,:,:3]*al+bg*(1-al)).astype(np.uint8)
    Image.fromarray(out).resize((out.shape[1]*2,out.shape[0]*2), Image.NEAREST).save(f'/workspace/paperdoll_1228/leather_parts_1230/from_generated/_work/farshin_clip{d}.png')
    Image.fromarray(S).save(f'/workspace/paperdoll_1228/leather_parts_1230/from_generated/_work/farshin_clip{d}_rgba.png')
print('ok')
