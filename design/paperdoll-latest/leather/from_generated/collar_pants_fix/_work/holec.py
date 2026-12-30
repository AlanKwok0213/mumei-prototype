
import numpy as np
from PIL import Image
from scipy import ndimage
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
hk=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_hk.png').convert('RGBA'))
rest=np.array(Image.open(base+'collar_pants_fix/_work/view/rest_hk_ov.png').convert('RGB'))
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
op=hk[...,3]>20
holes=ndimage.binary_fill_holes(op)&~op
ys,xs=np.where(holes)
lines=[]
for y,x in zip(ys,xs):
    lines.append(f'{x},{y} src {tuple(int(v) for v in src[y,x])} rest {tuple(int(v) for v in rest[y,x])}')
open(base+'collar_pants_fix/_work/view/holec.txt','w').write('\n'.join(lines))
# side by side armhole source vs rest bigger
row=np.concatenate([src[175:220,315:370], np.full((45,2,3),0,np.uint8), rest[175:220,315:370]],1)
Image.fromarray(row).resize((row.shape[1]*6,row.shape[0]*6), Image.NEAREST).save(base+'collar_pants_fix/_work/view/holecmp.png')
