
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
hk=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_hk.png').convert('RGBA'))
off=np.array(Image.open(base+'parts/leather_jerkin_torso.png').convert('RGBA'))
lines=[]
for y in range(146, 158):
    row=[]
    for x in range(320, 336):
        s=tuple(int(v) for v in src[y,x])
        h=tuple(int(v) for v in hk[y,x])
        o=tuple(int(v) for v in off[y,x])
        row.append(f'{x}:s{s} h{h} o{o}')
    lines.append(f'y{y} '+' | '.join(row))
open(base+'collar_pants_fix/_work/view/tiprgb.txt','w').write('\n'.join(lines))
