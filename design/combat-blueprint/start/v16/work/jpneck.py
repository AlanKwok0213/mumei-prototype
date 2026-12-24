
from PIL import Image
import numpy as np
R='/workspace/mumei-combat-blueprint/start/'
x=np.asarray(Image.open(R+'v13/chars/char_v13_japanese.png').convert('RGBA')).astype(int)
for y in range(150,240,6):
    row=[]
    for xx in range(150,280,6):
        r,g,b,a=x[y,xx]
        row.append(f'{r:3d},{g:3d},{b:3d}')
    print(y,' '.join(row))
