
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB')).astype(int)
v6=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_collar_v6try.png').convert('RGBA')).astype(int)
lines=[]
lines.append('SRC')
for y in range(146,164):
    row=[]
    for x in range(316,338):
        r,g,b=src[y,x]
        row.append(f'{x}:{r},{g},{b}')
    lines.append(f'y{y} '+' '.join(row))
lines.append('V6')
for y in range(146,164):
    row=[]
    for x in range(316,338):
        r,g,b,a=v6[y,x]
        row.append(f'{x}:{r},{g},{b},{a}')
    lines.append(f'y{y} '+' '.join(row))
open(base+'collar_pants_fix/_work/view/dumptip.txt','w').write('\n'.join(lines))
Image.fromarray(src[144:166,314:342].astype(np.uint8)).resize((336,264), Image.NEAREST).save(base+'collar_pants_fix/_work/view/src_tip_px.png')
bg=np.full(v6.shape[:2]+(3,),235,np.uint8)
al=v6[...,3:4]/255
comp=(v6[...,:3]*al+bg*(1-al)).astype(np.uint8)
Image.fromarray(comp[144:166,314:342]).resize((336,264), Image.NEAREST).save(base+'collar_pants_fix/_work/view/v6_tip_px.png')
