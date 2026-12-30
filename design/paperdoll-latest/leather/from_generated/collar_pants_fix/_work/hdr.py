
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB')).astype(int)
v6=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_collar_v6try.png').convert('RGBA'))
lines=[]
hdr='    '+''.join(str(x%10) for x in range(316,346))
lines.append(hdr)
lines.append('    '+''.join(str(x//10%10) for x in range(316,346)))
for y in range(146,160):
    row=''
    for x in range(316,346):
        r,g,b=src[y,x]
        lum=(r+g+b)/3
        if lum>220: ch='.'
        elif lum>180: ch=','
        elif lum>140: ch='+'
        elif lum>90: ch='o'
        else: ch='#'
        row+=ch
    lines.append(f'{y}  {row}')
lines.append('v6')
lines.append(hdr)
for y in range(146,160):
    row=''
    for x in range(316,346):
        a=v6[y,x,3]
        row += '#' if a>200 else ('+' if a>0 else '.')
    lines.append(f'{y}  {row}')
open(base+'collar_pants_fix/_work/view/hdr.txt','w').write('\n'.join(lines))
