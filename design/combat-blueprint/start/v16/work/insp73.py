
from PIL import Image
import numpy as np
R='/workspace/mumei-combat-blueprint/start/'
def load(p): return np.asarray(Image.open(p).convert('RGBA')).astype(int)
c=load('comp9_chinese.png')
v=load(R+'v15/chars/char_v15_chinese.png'); vp=np.zeros_like(c); vp[40:]=v
w=np.load('p6_wa_chinese.npy').astype(int)
for y in range(140,170,2):
    row=[]
    for x in range(236,262,2):
        p=c[y,x]; q=vp[y,x]
        row.append(f"{x}:{'/'.join(map(str,p[:3]))}|{'/'.join(map(str,q[:3]))}")
    print(y,' '.join(row))
d=(np.abs(c-vp).sum(2)>20)
print('diff bbox in eye area', )
ys,xs=np.where(d[130:180,220:280])
print(xs.min()+220,xs.max()+220,ys.min()+130,ys.max()+130,len(xs))
