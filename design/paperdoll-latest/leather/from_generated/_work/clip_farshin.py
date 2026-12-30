
import numpy as np, cv2, shutil
from PIL import Image
PARTS='/workspace/paperdoll_1228/leather_parts_1230/from_generated/parts/'
BODY='/workspace/paperdoll_1228/self_rig_inplace_run/v23/parts/'
L=np.array(Image.open(PARTS+'leather_trousers_shin_imgR.png').convert('RGBA'))
B=np.array(Image.open(BODY+'shin_imgR_arc.png').convert('RGBA'))
body=(B[:,:,3]>20).astype(np.uint8)
for d in (2,4,6,8,12):
    k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(d*2+1,d*2+1))
    allow=cv2.dilate(body,k)>0
    S=L.copy()
    S[:,:,3][~allow]=0
    la=S[:,:,3]>18
    print('dilate', d, 'unc', int(((body>0)&~la).sum()), 'out', int((la&~(body>0)).sum()))
