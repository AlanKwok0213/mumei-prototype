
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB')).astype(int)
v5=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_collar_v5.png').convert('RGBA'))

print('NEAR source rows leftmost dark pixels')
for y in range(145,165):
    row=[]
    for x in range(312,345):
        r,g,b=src[y,x]
        lum=(r+g+b)/3
        if lum<160 and r>=b:
            row.append(x)
    print(y, 'src dark', (min(row), max(row), len(row)) if row else None, 'v5 alpha left', end=' ')
    xs=np.where(v5[y,:,3]>20)[0]
    xs=xs[(xs>=312)&(xs<380)]
    print((int(xs.min()), int(xs.max())) if len(xs) else None)

print('\nFAR source right edge')
for y in range(142,175):
    row=[]
    for x in range(410,455):
        r,g,b=src[y,x]
        lum=(r+g+b)/3
        # leather dark-brown, not skin
        skin = r>150 and r-b>40 and g>110 and lum>120
        bg = min(r,g,b)>205 and max(r,g,b)-min(r,g,b)<28
        if (not skin) and (not bg) and lum<175:
            row.append(x)
    xs=np.where(v5[y,:,3]>20)[0]
    xs=xs[(xs>=390)&(xs<460)]
    print(y, 'src leather', (min(row), max(row)) if row else None, 'v5', (int(xs.min()), int(xs.max())) if len(xs) else None)

print('\nnear tip colors source')
for y in range(150,158):
    vals=[]
    for x in range(316,330):
        vals.append(f'{x}:{tuple(src[y,x])}')
    print(y, ' '.join(vals))
