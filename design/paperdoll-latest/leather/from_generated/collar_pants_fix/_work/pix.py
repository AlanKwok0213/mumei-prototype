
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
hk=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_hk.png').convert('RGBA'))
m=np.load(base+'collar_pants_fix/_work/leather_mask.npy')
lines=[]
lines.append('SOURCE near outer end RGB / mask')
for y in range(144, 164):
    row=[]
    for x in range(314, 340):
        r,g,b=src[y,x]
        tag='M' if m[y,x] else '.'
        row.append(f'{x}:{r},{g},{b}{tag}')
    lines.append(f'y{y} '+' '.join(row))
lines.append('')
lines.append('JERKIN near outer end RGBA')
for y in range(144, 164):
    row=[]
    for x in range(314, 340):
        r,g,b,a=hk[y,x]
        row.append(f'{x}:{r},{g},{b},{a}')
    lines.append(f'y{y} '+' '.join(row))
open(base+'collar_pants_fix/_work/view/pix.txt','w').write('\n'.join(lines))
