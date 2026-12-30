
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
Image.fromarray(src[125:200,370:460]).resize((450,375), Image.NEAREST).save(base+'collar_pants_fix/_work/view/srcfar.png')
v6=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_collar_v6try.png').convert('RGBA'))
bg=np.full(v6.shape[:2]+(3,),235,np.uint8)
al=v6[...,3:4].astype(np.float32)/255
comp=(v6[...,:3].astype(np.float32)*al+bg*(1-al)).astype(np.uint8)
Image.fromarray(comp[125:200,370:460]).resize((450,375), Image.NEAREST).save(base+'collar_pants_fix/_work/view/v6far.png')
