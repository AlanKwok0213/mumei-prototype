
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
def comp(im):
    bg=np.full(im.shape[:2]+(3,),235,np.uint8)
    al=im[...,3:4].astype(np.float32)/255
    return (im[...,:3].astype(np.float32)*al+bg*(1-al)).astype(np.uint8)
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
c=np.array(Image.open(base+'collar_pants_fix/_work/curve_near.png').convert('RGBA'))
a=src[138:190,305:365]
b=comp(c)[138:190,305:365]
gap=np.full((52,3,3),80,np.uint8)
Image.fromarray(np.concatenate([a,gap,b],axis=1)).resize(((60*2+3)*5,52*5), Image.NEAREST).save(base+'collar_pants_fix/_work/view/curveiso.png')
