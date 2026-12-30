
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB')).astype(int)
v6=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_collar_v6try.png').convert('RGBA'))
# classify
r,g,b=src[...,0],src[...,1],src[...,2]
lum=src.mean(2)
bg=(src.min(2)>205)&((src.max(2)-src.min(2))<28)
skin=(r>150)&(r-b>45)&(g>110)&(lum>120)
leather=(~bg)&(~skin)&(lum<170)&(r>=b)
print('near end silhouette source leather vs v6')
for y in range(144,166):
    s=''
    for x in range(316,352):
        ch='.'
        if leather[y,x]:
            ch='L'
        elif skin[y,x]:
            ch='s'
        elif not bg[y,x]:
            ch='o'
        if v6[y,x,3]>20:
            ch = ch.lower() if ch!='L' else 'J'
            if ch=='J':
                pass
            else:
                ch='*'  # v6 opaque but source not leather
        s+=ch
    print(y,s)
