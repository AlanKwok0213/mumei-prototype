
from PIL import Image
import numpy as np
def load(p): return np.asarray(Image.open(p).convert('RGBA')).astype(int)
c=load('comp11_japanese.png'); w=np.load('p6_wa_japanese.npy').astype(int)
for y in range(80,190,6):
    row=[]
    for x in range(150,215,4):
        p=c[y,x]; q=w[y,x]
        row.append(f"{x}:{'/'.join(map(str,p[:3]))}|{'/'.join(map(str,q[:3]))}")
    print(y,' '.join(row))
