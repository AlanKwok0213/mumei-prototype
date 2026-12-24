
from PIL import Image
import numpy as np
def load(p): return np.asarray(Image.open(p).convert('RGBA')).astype(int)
c=load('comp13_european.png'); c7=load('comp7_european.png')
for y in range(120,240,8):
    row=[]
    for x in range(250,300,4):
        p=c[y,x]
        row.append(f"{x}:{'/'.join(map(str,p))}")
    print(y,' '.join(row))
