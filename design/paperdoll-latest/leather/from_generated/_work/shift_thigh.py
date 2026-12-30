
import numpy as np, cv2
from PIL import Image
SRC='/workspace/paperdoll_1228/leather_parts_1230/from_generated/pass3_parts/'
BODY='/workspace/paperdoll_1228/self_rig_inplace_run/v23/parts/'

def stats(L, body, name):
    la=L[:,:,3]>18
    print(name, 'unc', int((body & ~la).sum()), 'out', int((la & ~body).sum()))

for ln, bn in [('leather_trousers_thigh_imgL.png','thigh_imgL_short_knee.png'),('leather_trousers_thigh_imgR.png','thigh_imgR_arc.png')]:
    L=np.array(Image.open(SRC+ln).convert('RGBA'))
    B=np.array(Image.open(BODY+bn).convert('RGBA'))
    body=B[:,:,3]>20
    stats(L, body, ln+' base')
    for dx in range(-8, 12, 2):
        M=np.float32([[1,0,dx],[0,1,0]])
        S=cv2.warpAffine(L, M, (768,768), flags=cv2.INTER_LINEAR, borderValue=(0,0,0,0))
        stats(S, body, f'  dx {dx}')
