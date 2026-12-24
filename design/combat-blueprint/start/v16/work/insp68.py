
from PIL import Image
import numpy as np
def load(p): return np.asarray(Image.open(p).convert('RGBA')).astype(int)
a=load('comp9_european.png'); b=load('comp12_european.png')
d=np.abs(a-b).sum(2)>8
ys,xs=np.where(d)
print(d.sum(), xs.min(),xs.max(),ys.min(),ys.max())
for y in range(0,200,10):
    row=np.where(d[y])[0]
    if len(row): print(y,row.min(),row.max(),len(row))
