
import os, numpy as np, cv2
from PIL import Image
SRC='/workspace/paperdoll_1228/leather_parts_1230/from_generated/pass3_parts/'
PARTS='/workspace/paperdoll_1228/leather_parts_1230/from_generated/parts/'
BODY='/workspace/paperdoll_1228/self_rig_inplace_run/v23/parts/'

def clip(ln, bn, dilate):
    L=np.array(Image.open(SRC+ln).convert('RGBA'))
    B=np.array(Image.open(BODY+bn).convert('RGBA'))
    body=(B[:,:,3]>20).astype(np.uint8)
    k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(dilate*2+1, dilate*2+1))
    allow=cv2.dilate(body,k)>0
    L[:,:,3][~allow]=0
    Image.fromarray(L).save(PARTS+ln)
    la=L[:,:,3]>18
    print(ln, 'dil', dilate, 'unc', int(((body>0)&~la).sum()), 'out_of_body', int((la & ~(body>0)).sum()))

for d in (1,3,5):
    clip('leather_trousers_thigh_imgL.png','thigh_imgL_short_knee.png', d)
    clip('leather_trousers_thigh_imgR.png','thigh_imgR_arc.png', d)
# keep dilate 3 result
clip('leather_trousers_thigh_imgL.png','thigh_imgL_short_knee.png', 3)
clip('leather_trousers_thigh_imgR.png','thigh_imgR_arc.png', 3)
