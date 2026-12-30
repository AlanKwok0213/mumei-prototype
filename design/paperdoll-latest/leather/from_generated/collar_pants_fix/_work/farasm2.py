
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
f=np.array(Image.open(base+'collar_pants_fix/_work/v6f_00.png').convert('RGB'))
a=src[120:200,340:460]
b=f[120:200,340:460]
gap=np.full((80,3,3),80,np.uint8)
Image.fromarray(np.concatenate([a,gap,b],axis=1)).resize(((120*2+3)*3,80*3), Image.NEAREST).save(base+'collar_pants_fix/_work/view/farasm2.png')
