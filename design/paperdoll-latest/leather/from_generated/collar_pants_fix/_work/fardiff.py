
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
hk=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_hk.png').convert('RGBA'))
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
rest=np.array(Image.open(base+'collar_pants_fix/_work/view/rest_hk_ov.png').convert('RGB'))
m=np.load(base+'collar_pants_fix/_work/leather_mask.npy')
lines=[]
for y in range(138,180):
    s=''
    for x in range(382,445):
        a=hk[y,x,3]>20
        lum=int(src[y,x].astype(int).sum()//3)
        leather=bool(m[y,x])
        if a and leather: s+='B'  # both
        elif a and not leather: s+='J'  # jerkin only
        elif (not a) and leather: s+='M'  # mask only
        else: s+='.'
    lines.append(f'{y} {s}')
# fringe colors
lines.append('JERKIN ONLY pixels')
for y in range(138,185):
    for x in range(382,448):
        if hk[y,x,3]>20 and not m[y,x]:
            lines.append(f'  {x},{y} a{int(hk[y,x,3])} j{tuple(int(v) for v in hk[y,x,:3])} src{tuple(int(v) for v in src[y,x])} rest{tuple(int(v) for v in rest[y,x])}')
lines.append('MASK ONLY in far collar box')
for y in range(138,185):
    for x in range(382,448):
        if hk[y,x,3]<=20 and m[y,x]:
            lines.append(f'  {x},{y} src{tuple(int(v) for v in src[y,x])} rest{tuple(int(v) for v in rest[y,x])}')
open(base+'collar_pants_fix/_work/view/fardiff.txt','w').write('\n'.join(lines))
