
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
v6=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_collar_v6try.png').convert('RGBA'))
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB')).astype(int)
lines=[]
for y in range(148,158):
    row=[]
    for x in range(320,338):
        r,g,b=src[y,x]
        a=int(v6[y,x,3])
        row.append(f'{x}:{r},{g},{b}/a{a}')
    lines.append(str(y)+' '+' '.join(row))
open(base+'collar_pants_fix/_work/view/rgbend.txt','w').write('\n'.join(lines))
