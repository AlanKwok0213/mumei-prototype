
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
v6=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_collar_v6try.png').convert('RGBA'))
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
lines=[]
for y in range(148,200):
    xs=np.where(v6[y,:,3]>0)[0]
    # leftmost run
    if len(xs)==0:
        lines.append(f'y{y} empty'); continue
    runs=[]
    start=xs[0]; prev=xs[0]
    for x in xs[1:]:
        if x>prev+1:
            runs.append((int(start),int(prev)))
            start=x
        prev=x
    runs.append((int(start),int(prev)))
    lines.append(f'y{y} {runs[:4]}')
open(base+'collar_pants_fix/_work/view/leftedge.txt','w').write('\n'.join(lines))
def comp(im):
    bg=np.full(im.shape[:2]+(3,),235,np.uint8)
    al=im[...,3:4].astype(np.float32)/255
    return (im[...,:3].astype(np.float32)*al+bg*(1-al)).astype(np.uint8)
Image.fromarray(np.concatenate([src[140:200,310:370], comp(v6)[140:200,310:370]],axis=1)).resize((480,240), Image.NEAREST).save(base+'collar_pants_fix/_work/view/leftedge.png')
