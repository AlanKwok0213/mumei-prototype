
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
Image.fromarray(src[140:175,312:350]).resize((456,420), Image.NEAREST).save(base+'collar_pants_fix/_work/view/bigsrc.png')
def comp(im):
    bg=np.full(im.shape[:2]+(3,),235,np.uint8)
    al=im[...,3:4].astype(np.float32)/255
    return (im[...,:3].astype(np.float32)*al+bg*(1-al)).astype(np.uint8)
v6=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_collar_v6try.png').convert('RGBA'))
Image.fromarray(comp(v6)[140:175,312:350]).resize((456,420), Image.NEAREST).save(base+'collar_pants_fix/_work/view/bigv6.png')
