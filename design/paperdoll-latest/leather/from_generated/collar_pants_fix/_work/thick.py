
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
v6=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_collar_v6try.png').convert('RGBA'))
print('v6 near collar alpha rows')
for y in range(144,160):
    xs=np.where(v6[y,310:360,3]>20)[0]+310
    print(y, xs.tolist())
