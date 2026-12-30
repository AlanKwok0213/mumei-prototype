
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB')).astype(int)
v6=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_collar_v6try.png').convert('RGBA'))
fi=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_far_i.png').convert('RGBA'))
lines=[]
lines.append('SRC lum / darkness map far')
for y in range(138,164):
    row=''
    for x in range(390,420):
        r,g,b=src[y,x]
        lum=(r+g+b)/3
        if lum>220: ch='.'
        elif lum>180: ch=','
        elif lum>140: ch='+'
        elif lum>90: ch='o'
        else: ch='#'
        row+=ch
    lines.append(f'y{y} {row}')
lines.append('V6 alpha')
for y in range(138,164):
    row=''
    for x in range(390,420):
        row += '#' if v6[y,x,3]>0 else '.'
    lines.append(f'y{y} {row}')
lines.append('I alpha')
for y in range(138,164):
    row=''
    for x in range(390,420):
        row += '#' if fi[y,x,3]>0 else '.'
    lines.append(f'y{y} {row}')
lines.append('NEAR src')
for y in range(144,160):
    row=''
    for x in range(316,345):
        r,g,b=src[y,x]
        lum=(r+g+b)/3
        if lum>220: ch='.'
        elif lum>180: ch=','
        elif lum>140: ch='+'
        elif lum>90: ch='o'
        else: ch='#'
        row+=ch
    lines.append(f'y{y} {row}')
lines.append('NEAR v6')
for y in range(144,160):
    row=''
    for x in range(316,345):
        row += '#' if v6[y,x,3]>0 else '.'
    lines.append(f'y{y} {row}')
open(base+'collar_pants_fix/_work/view/silfar.txt','w').write('\n'.join(lines))
