
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB')).astype(int)
v5=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_collar_v5.png').convert('RGBA'))

print('NEAR tip v5 alpha and source rgb')
for y in range(146,162):
    bits=[]
    for x in range(316,336):
        a=int(v5[y,x,3])
        s=tuple(int(v) for v in src[y,x])
        bits.append(f'{x}:a{a}/s{s}')
    print('y', y)
    print('  ', ' | '.join(bits))

print('\nFAR left tip and right corner')
for y in range(140,168):
    bits=[]
    for x in range(390,410):
        a=int(v5[y,x,3])
        s=tuple(int(v) for v in src[y,x])
        if a>0 or (s[0]<200):
            bits.append(f'{x}:a{a}/s{s}')
    print('y', y, 'LEFT', ' | '.join(bits))

print('\nFAR right')
for y in range(150,172):
    bits=[]
    for x in range(424,446):
        a=int(v5[y,x,3])
        s=tuple(int(v) for v in src[y,x])
        bits.append(f'{x}:a{a}/s{s[0]},{s[1]},{s[2]}')
    print('y', y, ' | '.join(bits))
