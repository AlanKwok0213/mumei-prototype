
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
hk=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_hk.png').convert('RGBA'))
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
rest=np.array(Image.open(base+'collar_pants_fix/_work/view/rest_sidemask.png').convert('RGB'))
lines=[]
lines.append('JERKIN alpha')
lines.append('   '+''.join(str(x%10) for x in range(384,430)))
for y in range(140,176):
    s=''
    for x in range(384,430):
        a=int(hk[y,x,3])
        s += '.' if a<20 else ('+' if a<200 else '#')
    lines.append(f'{y} {s}')
lines.append('SOURCE dark leather-ish (lum<120 and not skin?)')
for y in range(140,176):
    s=''
    for x in range(384,430):
        r,g,b=[int(v) for v in src[y,x]]
        lum=(r+g+b)//3
        # leather is brown darker, skin lighter
        if lum>210: s+='.'
        elif lum>170: s+=','
        elif lum>130: s+=':'
        elif lum>90: s+='+'
        elif lum>50: s+='o'
        else: s+='#'
    lines.append(f'{y} {s}')
lines.append('REST')
for y in range(140,176):
    s=''
    for x in range(384,430):
        r,g,b=[int(v) for v in rest[y,x]]
        lum=(r+g+b)//3
        if lum>210: s+='.'
        elif lum>170: s+=','
        elif lum>130: s+=':'
        elif lum>90: s+='+'
        elif lum>50: s+='o'
        else: s+='#'
    lines.append(f'{y} {s}')
open(base+'collar_pants_fix/_work/view/farshape.txt','w').write('\n'.join(lines))
