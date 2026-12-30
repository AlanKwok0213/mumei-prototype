
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB')).astype(int)
v6=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_collar_v6try.png').convert('RGBA'))
out=np.full_like(src, 235)
al=v6[...,3]>0
out[al]=src[al]
# also show source collar region
Image.fromarray(out[130:210,310:450].astype(np.uint8)).resize((420,240), Image.NEAREST).save(base+'collar_pants_fix/_work/view/src_masked.png')
