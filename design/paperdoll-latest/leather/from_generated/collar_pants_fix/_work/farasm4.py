
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
f=np.array(Image.open(base+'collar_pants_fix/_work/v6f_00.png').convert('RGB'))
a=src[120:190,330:470]
b=f[100:190,330:500]
# save separately
Image.fromarray(a).resize((a.shape[1]*4,a.shape[0]*4), Image.NEAREST).save(base+'collar_pants_fix/_work/view/srcwide.png')
Image.fromarray(b).resize((b.shape[1]*3,b.shape[0]*3), Image.NEAREST).save(base+'collar_pants_fix/_work/view/asmwide.png')
