
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
v6=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_collar_v6try.png').convert('RGBA'))
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB')).astype(int)
print('near collar alpha x320-350')
for y in range(144,162):
    s=''
    for x in range(320,352):
        s += '#' if v6[y,x,3]>20 else '.'
    print(y, s)
print('\nholes source colors')
for y in range(150,158):
    for x in range(323,340):
        if v6[y,x,3]<=20:
            print(y,x,tuple(int(v) for v in src[y,x]))
