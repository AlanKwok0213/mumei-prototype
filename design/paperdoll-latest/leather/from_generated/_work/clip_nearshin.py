
import numpy as np, cv2
from PIL import Image
PARTS='/workspace/paperdoll_1228/leather_parts_1230/from_generated/parts/'
BODY='/workspace/paperdoll_1228/self_rig_inplace_run/v23/parts/'
for ln,bn in [('leather_trousers_shin_imgL.png','shin_imgL_arc.png'),('leather_boot_foot_imgL.png','foot_imgL_arc.png')]:
    L=np.array(Image.open(PARTS+ln).convert('RGBA'))
    B=np.array(Image.open(BODY+bn).convert('RGBA'))
    body=(B[:,:,3]>20).astype(np.uint8)
    la=L[:,:,3]>18
    print(ln,'unc',int(((body>0)&~la).sum()),'out',int((la&~(body>0)).sum()))
    for d in (2,4,6,8):
        k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(d*2+1,d*2+1))
        allow=cv2.dilate(body,k)>0
        S=L.copy(); S[:,:,3][~allow]=0
        la2=S[:,:,3]>18
        print('  d',d,'unc',int(((body>0)&~la2).sum()),'out',int((la2&~(body>0)).sum()))
        if ln.startswith('leather_trousers'):
            ys,xs=np.where(S[:,:,3]>8)
            crop=S[max(0,ys.min()-8):ys.max()+8, max(0,xs.min()-8):xs.max()+8]
            bg=np.zeros(crop.shape[:2]+(3,),np.uint8); bg[:]=(255,0,255)
            al=crop[:,:,3:4]/255.0
            out=(crop[:,:,:3]*al+bg*(1-al)).astype(np.uint8)
            Image.fromarray(out).resize((out.shape[1]*2,out.shape[0]*2), Image.NEAREST).save(f'/workspace/paperdoll_1228/leather_parts_1230/from_generated/_work/nearshin_clip{d}.png')
