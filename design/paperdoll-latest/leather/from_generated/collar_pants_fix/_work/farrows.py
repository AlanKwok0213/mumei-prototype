
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
v6=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_collar_v6try.png').convert('RGBA'))
lines=[]
for y in range(140,175):
    xs=np.where(v6[y,385:430,3]>0)[0]+385
    if len(xs)==0:
        lines.append(f'y{y} empty'); continue
    runs=[]; start=int(xs[0]); prev=int(xs[0])
    for x in xs[1:]:
        x=int(x)
        if x>prev+1:
            runs.append((start,prev)); start=x
        prev=x
    runs.append((start,prev))
    lines.append(f'y{y} {runs}')
open(base+'collar_pants_fix/_work/view/farrows.txt','w').write('\n'.join(lines))
