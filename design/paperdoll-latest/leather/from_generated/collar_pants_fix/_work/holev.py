
import numpy as np
from PIL import Image
from scipy import ndimage
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
hk=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_hk.png').convert('RGBA'))
rest=np.array(Image.open(base+'collar_pants_fix/_work/view/rest_hk_ov.png').convert('RGB'))
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
op=hk[...,3]>20
holes=ndimage.binary_fill_holes(op)&~op
vis=rest.copy(); vis[holes]=[255,0,0]
Image.fromarray(vis[175:220,315:370]).resize((330,270), Image.NEAREST).save(base+'collar_pants_fix/_work/view/holev.png')
lines=[]
for y in range(186,208):
    s=''
    for x in range(330,355):
        if holes[y,x]: s+='H'
        elif op[y,x]: s+='J'
        else: s+='.'
    lines.append(f'{y} {s} rest '+ ' '.join(f'{x}:{tuple(int(v) for v in rest[y,x])}' for x in range(336,350)))
open(base+'collar_pants_fix/_work/view/holev.txt','w').write('\n'.join(lines))
