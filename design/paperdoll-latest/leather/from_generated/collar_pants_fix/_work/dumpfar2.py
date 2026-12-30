
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB')).astype(int)
v6=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_collar_v6try.png').convert('RGBA')).astype(int)
lines=['SRC']
for y in range(138,162):
    row=[]
    for x in range(388,412):
        rr,g,b=src[y,x]
        row.append(f'{x}:{rr},{g},{b}')
    lines.append(f'y{y} '+' '.join(row))
lines.append('V6')
for y in range(138,162):
    row=[]
    for x in range(388,412):
        rr,g,b,a=v6[y,x]
        row.append(f'{x}:{rr},{g},{b},{a}')
    lines.append(f'y{y} '+' '.join(row))
open(base+'collar_pants_fix/_work/view/dumpfar2.txt','w').write('\n'.join(lines))
