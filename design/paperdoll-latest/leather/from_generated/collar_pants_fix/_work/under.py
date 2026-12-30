
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB')).astype(int)
v6=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_collar_v6try.png').convert('RGBA'))
print('far underside v6 vs src')
for y in range(146,160):
    vals=[]
    for x in range(394,412):
        if v6[y,x,3]>20:
            vals.append('%d:v%d,%d,%d/s%d,%d,%d'%(x,v6[y,x,0],v6[y,x,1],v6[y,x,2],src[y,x,0],src[y,x,1],src[y,x,2]))
    print(y, ' '.join(vals))
