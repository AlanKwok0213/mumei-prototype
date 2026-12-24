
from PIL import Image
import numpy as np
R='/workspace/mumei-combat-blueprint/start/'
def load(p): return np.asarray(Image.open(p).convert('RGBA')).astype(int)
c=load('comp14_japanese.png')
v=load(R+'v15/chars/char_v15_japanese.png'); vp=np.zeros_like(c); vp[40:]=v
w=np.load('p6_wa_japanese.npy').astype(int)
# find top of dark mask around x 230
for x in range(200,280,10):
    col=[]
    for y in range(40,110):
        p=c[y,x]
        col.append(f"{y}:{p[0]}/{p[1]}/{p[2]}/{p[3]}")
    print(x,' '.join(col))
