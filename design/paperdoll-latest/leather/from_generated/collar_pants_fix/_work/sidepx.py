
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
rest=np.array(Image.open(base+'collar_pants_fix/_work/view/rest_full.png').convert('RGB'))
hk=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_hk.png').convert('RGBA'))
m=np.load(base+'collar_pants_fix/_work/leather_mask.npy')
lines=[]
for y in [170,185,200,215,230,245,260,275,290,305]:
    # left edge of jerkin
    xs=np.where(hk[y,:,3]>20)[0]
    if len(xs)==0: continue
    x0=xs.min()
    row=[]
    for x in range(x0-6, x0+8):
        row.append(f'{x}:src{tuple(int(v) for v in src[y,x])} rest{tuple(int(v) for v in rest[y,x])} j{int(hk[y,x,3])} m{int(m[y,x])}')
    lines.append(f'LEFT y{y} edge {x0}\n  '+' '.join(row))
    x1=xs.max()
    row=[]
    for x in range(x1-6, x1+8):
        row.append(f'{x}:src{tuple(int(v) for v in src[y,x])} rest{tuple(int(v) for v in rest[y,x])} j{int(hk[y,x,3])} m{int(m[y,x])}')
    lines.append(f'RIGHT y{y} edge {x1}\n  '+' '.join(row))
open(base+'collar_pants_fix/_work/view/sidepx.txt','w').write('\n'.join(lines))
