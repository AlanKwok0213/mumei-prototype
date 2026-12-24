
from PIL import Image
import numpy as np
def load(p): return np.asarray(Image.open(p).convert('RGBA')).astype(int)
c=load('comp9_japanese.png'); c10=load('comp10_japanese.png')
for y in range(96,160,4):
    row=[]
    for x in range(168,206,3):
        p=c[y,x]; q=c10[y,x]
        row.append(f'{x}:'+','.join(map(str,p[:3]))+('' if (p==q).all() else '*'))
    print(y,' '.join(row))
