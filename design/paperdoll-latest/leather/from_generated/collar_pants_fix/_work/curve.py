
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
v6=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_collar_v6try.png').convert('RGBA'))
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB')).astype(int)
print('columns x320-345, v6 y span in collar band and source')
for x in range(320,346):
    ys=np.where(v6[:,x,3]>20)[0]
    ys=ys[(ys>=140)&(ys<=175)]
    print('x', x, 'v6', ys.tolist())
