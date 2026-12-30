
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
rest=np.array(Image.open(base+'collar_pants_fix/_work/view/rest_full.png').convert('RGB'))
box=(160,305,325,460)
y0,x0,y1,x1=box
a=src[y0:y1,x0:x1]; b=rest[y0:y1,x0:x1]
gap=np.full((y1-y0,4,3),20,np.uint8)
row=np.concatenate([a,gap,b],1)
Image.fromarray(row).resize((row.shape[1]*3,row.shape[0]*3), Image.NEAREST).save(base+'collar_pants_fix/_work/view/sides.png')
