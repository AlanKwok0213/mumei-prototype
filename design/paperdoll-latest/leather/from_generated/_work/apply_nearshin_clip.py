
import numpy as np, cv2, shutil, os
from PIL import Image
PARTS='/workspace/paperdoll_1228/leather_parts_1230/from_generated/parts/'
BODY='/workspace/paperdoll_1228/self_rig_inplace_run/v23/parts/'
BK='/workspace/paperdoll_1228/leather_parts_1230/from_generated/before_nearshin_clip/'
os.makedirs(BK, exist_ok=True)
shutil.copy2(PARTS+'leather_trousers_shin_imgL.png', BK+'leather_trousers_shin_imgL.png')
L=np.array(Image.open(PARTS+'leather_trousers_shin_imgL.png').convert('RGBA'))
B=np.array(Image.open(BODY+'shin_imgL_arc.png').convert('RGBA'))
body=(B[:,:,3]>20).astype(np.uint8)
d=4
k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(d*2+1,d*2+1))
allow=cv2.dilate(body,k)
soft=cv2.GaussianBlur(allow*255,(0,0),0.8)
S=L.copy()
S[:,:,3]=np.minimum(S[:,:,3], soft)
S[:,:,3][S[:,:,3]<18]=0
Image.fromarray(S).save(PARTS+'leather_trousers_shin_imgL.png')
la=S[:,:,3]>18
print('unc', int(((body>0)&~la).sum()), 'out', int((la&~(body>0)).sum()))
