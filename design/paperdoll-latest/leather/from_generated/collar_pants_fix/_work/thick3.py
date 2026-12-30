
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
v6=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_collar_v6try.png').convert('RGBA'))
lines=[]
for x in range(322,345):
    ys=np.where(v6[140:175,x,3]>0)[0]+140
    lines.append(f'x{x} ys={ys.tolist()}')
open(base+'collar_pants_fix/_work/view/thick3.txt','w').write('\n'.join(lines))
