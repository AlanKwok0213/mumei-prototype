
from PIL import Image
import numpy as np, cv2
def load(p): return np.asarray(Image.open(p).convert('RGBA')).astype(int)
jobs=[('jp_top','japanese',(180,45,300,95)),('jp_left','japanese',(160,100,200,190))]
for nm,k,b in jobs:
    c=load(f'comp15_{k}.png'); w=np.load(f'p6_wa_{k}.npy').astype(int)
    x0,y0,x1,y1=b
    for y in range(y0,y1,1):
        s=[]
        for x in range(x0,x1):
            dd=np.abs(c[y,x,:3]-w[y,x,:3]).sum()
            if dd>25 and w[y,x,3]>200:
                s.append(f"{x}:{c[y,x,:3].tolist()}|{w[y,x,:3].tolist()}")
        if s: print(nm,y,' '.join(s))
