
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
v5=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_collar_v5.png').convert('RGBA'))
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB')).astype(int)
print('v5 opaque pixels in far outer region x>=428 y 155..200')
for y in range(155,205):
    xs=np.where(v5[y,:,3]>20)[0]
    xs=xs[xs>=426]
    if len(xs):
        cols=[]
        for x in xs:
            cols.append(f'{x}:{tuple(int(v) for v in v5[y,x,:3])}/s{tuple(int(v) for v in src[y,x])}')
        print(y, ' '.join(cols))

print('\nnear tip alpha map')
for y in range(145,160):
    s=''
    for x in range(318,340):
        s += '#' if v5[y,x,3]>20 else '.'
    print(y, s)

print('\nfar collar alpha map x390-445')
for y in range(140,185):
    s=''
    for x in range(388,446):
        s += '#' if v5[y,x,3]>20 else '.'
    print(y, s)
