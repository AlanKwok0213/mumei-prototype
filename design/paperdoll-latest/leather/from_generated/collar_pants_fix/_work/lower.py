
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
v6=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_collar_v6try.png').convert('RGBA'))
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB')).astype(int)
print('v6 near collar rows')
for y in range(146,162):
    s=''
    for x in range(318,350):
        s += '#' if v6[y,x,3]>20 else '.'
    print(y, s)
print('source darkness map near end, # dark leather, + mid, . light')
for y in range(146,162):
    s=''
    for x in range(318,350):
        lum=src[y,x].mean()
        r,g,b=src[y,x]
        if lum<110 and r>=b-5:
            s+='#'
        elif lum<170 and r>b:
            s+='+'
        else:
            s+='.'
    print(y, s)
