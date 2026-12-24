
from PIL import Image
import numpy as np
R='/workspace/mumei-combat-blueprint/start/'
def load(p): return np.asarray(Image.open(p).convert('RGBA')).astype(int)
c=load('comp15_japanese.png'); p=load('comp14_japanese.png')
w=np.load('p6_wa_japanese.npy').astype(int)
v=load(R+'v15/chars/char_v15_japanese.png'); vp=np.zeros_like(c); vp[40:]=v
# tan pixels: r>120, r>b+50, g>60
def tan(a): return (a[...,0]>110)&(a[...,0]>a[...,2]+50)&(a[...,1]>55)&(a[...,3]>100)
t=tan(c); t[:40]=False; t[300:]=False
ys,xs=np.where(t)
print('tan in head',len(xs))
# group by rows
for y in range(50,80,2):
    xx=np.where(t[y])[0]
    if len(xx): print(y,xx.tolist())
for (y,x) in [(63,240),(62,238)]:
    print(y,x,'c',c[y,x],'c14',p[y,x],'wa',w[y,x],'v15',vp[y,x])
