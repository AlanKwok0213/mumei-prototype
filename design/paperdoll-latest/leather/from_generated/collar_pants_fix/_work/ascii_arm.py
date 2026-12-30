
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
hk=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_hk.png').convert('RGBA'))
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
def dump(y0,y1,x0,x1,path):
    lines=[]
    lines.append('x ' + ''.join(str((x//10)%10) for x in range(x0,x1)))
    lines.append('  ' + ''.join(str(x%10) for x in range(x0,x1)))
    for y in range(y0,y1):
        s=''
        for x in range(x0,x1):
            a=hk[y,x,3]
            if a<20:
                s+='.'
            else:
                r,g,b=[int(v) for v in hk[y,x,:3]]
                lum=(r+g+b)//3
                s += '#' if lum<40 else ('+' if lum<80 else ('o' if lum<130 else 'O'))
        lines.append(f'{y:3d} {s}')
    lines.append('SOURCE lum')
    for y in range(y0,y1):
        s=''
        for x in range(x0,x1):
            r,g,b=[int(v) for v in src[y,x]]
            lum=(r+g+b)//3
            if lum>210: s+='.'
            elif lum>160: s+=','
            elif lum>110: s+=':'
            elif lum>70: s+='+'
            elif lum>40: s+='o'
            else: s+='#'
        lines.append(f'{y:3d} {s}')
    open(path,'w').write('\n'.join(lines))
dump(170,250,315,370, base+'collar_pants_fix/_work/view/ascii_arm.txt')
dump(132,190,385,450, base+'collar_pants_fix/_work/view/ascii_far.txt')
dump(136,175,316,370, base+'collar_pants_fix/_work/view/ascii_near2.txt')
