
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
hk=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_hk.png').convert('RGBA'))
m=np.load(base+'collar_pants_fix/_work/leather_mask.npy')
lines=[]
for y in range(146, 162):
    row=[]
    for x in range(316, 342):
        r,g,b=[int(v) for v in src[y,x]]
        a=int(hk[y,x,3])
        tag='M' if m[y,x] else '.'
        row.append(f'{x}:{r},{g},{b}{tag}/a{a}')
    lines.append(f'y{y} '+' '.join(row))
open(base+'collar_pants_fix/_work/view/miss.txt','w').write('\n'.join(lines))
