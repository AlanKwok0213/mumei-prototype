
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB')).astype(int)
v6=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_collar_v6try.png').convert('RGBA'))
# source leather-ish: dark brown
lum=src.mean(2)
leather=(lum<150)&(src[...,0]>=src[...,2]-5)&(src[...,0]>src[...,2])
lines=['source leather-ish']
for y in range(144,160):
    row=''
    for x in range(318,350):
        row += '#' if leather[y,x] else '.'
    lines.append(f'y{y} {row}')
lines.append('v6')
for y in range(144,160):
    row=''
    for x in range(318,350):
        row += '#' if v6[y,x,3]>0 else '.'
    lines.append(f'y{y} {row}')
# diff where source leather and v6 transparent
lines.append('src leather & v6 clear')
for y in range(144,165):
    xs=[x for x in range(310,360) if leather[y,x] and v6[y,x,3]==0]
    if xs: lines.append(f'y{y} {xs}')
lines.append('v6 opaque & not src leather')
for y in range(140,170):
    xs=[x for x in range(310,360) if v6[y,x,3]>0 and not leather[y,x]]
    if xs: lines.append(f'y{y} {xs}')
open(base+'collar_pants_fix/_work/view/thick2.txt','w').write('\n'.join(lines))
