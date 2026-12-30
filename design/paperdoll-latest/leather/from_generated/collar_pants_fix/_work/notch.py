
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
hk=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_hk.png').convert('RGBA'))
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
lines=[]
for y in range(148,170):
    bits=[]
    for x in range(390,408):
        bits.append(f'{x} a{int(hk[y,x,3])} s{tuple(int(v) for v in src[y,x])}')
    lines.append(f'Y{y} '+' | '.join(bits))
open(base+'collar_pants_fix/_work/view/notch.txt','w').write('\n'.join(lines))
