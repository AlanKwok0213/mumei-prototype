
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
v6=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_collar_v6try.png').convert('RGBA'))
fi=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_far_i.png').convert('RGBA'))
lines=[]
for name,im,rgba in [('SRC',src,False),('V6',v6,True),('I',fi,True)]:
    lines.append(name)
    for y in range(136,166):
        row=[]
        for x in range(388,416):
            if rgba:
                r,g,b,a=im[y,x]
                row.append(f'{x}:{r},{g},{b},{a}')
            else:
                r,g,b=im[y,x]
                row.append(f'{x}:{r},{g},{b}')
        lines.append(f'y{y} '+' '.join(row))
open(base+'collar_pants_fix/_work/view/dumpfar.txt','w').write('\n'.join(lines))
