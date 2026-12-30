
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB')).astype(int)
v6=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_collar_v6try.png').convert('RGBA'))
fi=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_far_i.png').convert('RGBA'))
lines=[]
hdr='    '+''.join(str(x%10) for x in range(390,430))
lines.append(hdr)
lines.append('src')
for y in range(140,164):
    row=''
    for x in range(390,430):
        r,g,b=src[y,x]
        lum=(r+g+b)/3
        if lum>220: ch='.'
        elif lum>180: ch=','
        elif lum>140: ch='+'
        elif lum>90: ch='o'
        else: ch='#'
        row+=ch
    lines.append(f'{y} {row}')
lines.append('v6 alpha and lum')
for y in range(140,164):
    row=''
    for x in range(390,430):
        if v6[y,x,3]==0:
            row+='.'
        else:
            lum=v6[y,x,:3].astype(int).mean()
            row += '#' if lum<90 else ('o' if lum<140 else '+')
    lines.append(f'{y} {row}')
lines.append('I')
for y in range(140,164):
    row=''
    for x in range(390,430):
        if fi[y,x,3]==0:
            row+='.'
        else:
            lum=fi[y,x,:3].astype(int).mean()
            row += '#' if lum<90 else ('o' if lum<140 else '+')
    lines.append(f'{y} {row}')
open(base+'collar_pants_fix/_work/view/farhdr.txt','w').write('\n'.join(lines))
