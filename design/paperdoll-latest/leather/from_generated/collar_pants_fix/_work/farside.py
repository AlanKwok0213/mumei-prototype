
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
v6=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_collar_v6try.png').convert('RGBA'))
def comp(im):
    bg=np.full(im.shape[:2]+(3,),235,np.uint8)
    al=im[...,3:4].astype(np.float32)/255
    return (im[...,:3].astype(np.float32)*al+bg*(1-al)).astype(np.uint8)
a=src[130:180,385:440]
b=comp(v6)[130:180,385:440]
gap=np.full((50,3,3),80,np.uint8)
Image.fromarray(np.concatenate([a,gap,b],axis=1)).resize((a.shape[1]*12, a.shape[0]*6), Image.NEAREST).save(base+'collar_pants_fix/_work/view/farside.png')
