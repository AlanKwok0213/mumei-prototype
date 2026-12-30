
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
def comp(im):
    bg=np.full(im.shape[:2]+(3,),235,np.uint8)
    al=im[...,3:4].astype(np.float32)/255
    return (im[...,:3].astype(np.float32)*al+bg*(1-al)).astype(np.uint8)
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
k=np.array(Image.open(base+'collar_pants_fix/_work/far_K.png').convert('RGBA'))
v6=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_collar_v6try.png').convert('RGBA'))
h=np.array(Image.open(base+'collar_pants_fix/_work/man_H.png').convert('RGBA'))
a=src[128:185,380:450]
b=comp(v6)[128:185,380:450]
c=comp(k)[128:185,380:450]
gap=np.full((57,3,3),80,np.uint8)
Image.fromarray(np.concatenate([a,gap,b,gap,c],axis=1)).resize(((70*3+6)*4,57*4), Image.NEAREST).save(base+'collar_pants_fix/_work/view/kview.png')
# near H
a=src[140:175,312:355]
b=comp(v6)[140:175,312:355]
c=comp(h)[140:175,312:355]
gap=np.full((35,2,3),80,np.uint8)
Image.fromarray(np.concatenate([a,gap,b,gap,c],axis=1)).resize(((43*3+4)*6,35*6), Image.NEAREST).save(base+'collar_pants_fix/_work/view/hview.png')
