
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
v6=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_collar_v6try.png').convert('RGBA'))
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB')).astype(int)
lines=[]
lines.append('v6 left edge x by row')
for y in range(145,200):
    xs=np.where(v6[y,:,3]>0)[0]
    xs=xs[xs<370]
    if len(xs):
        lines.append(f'y{y} left {xs.min()} span {xs.min()}-{xs.max()} n {len(xs)}')
    else:
        lines.append(f'y{y} empty')
open(base+'collar_pants_fix/_work/view/outer.txt','w').write('\n'.join(lines))
