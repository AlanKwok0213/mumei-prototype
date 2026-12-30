
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB')).astype(int)
lines=[]
for y in range(150,190):
    row=[]
    for x in range(312,352):
        r,g,b=src[y,x]
        lum=(r+g+b)//3
        row.append(f'{lum:3d}')
    lines.append(f'y{y} '+' '.join(row))
lines.append('x   '+' '.join(f'{x%100:3d}' for x in range(312,352)))
open(base+'collar_pants_fix/_work/view/outerband.txt','w').write('\n'.join(lines))
