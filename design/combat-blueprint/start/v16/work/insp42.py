
from PIL import Image
import numpy as np
R='/workspace/mumei-combat-blueprint/start/'
def load(p): return np.asarray(Image.open(p).convert('RGBA')).astype(int)
k='japanese'
v=load(R+f'v15/chars/char_v15_{k}.png'); vp=np.zeros((v.shape[0]+40,)+v.shape[1:],int); vp[40:]=v
c=load('comp7_japanese.png'); c6=load('comp6_japanese.png')
d=(np.abs(c-vp).sum(2)>30)
print('diff rows', [(y,int(d[y].sum())) for y in range(0,500,20)])
for y in [200,260,300,330]:
  for x in range(40,200,20):
    print(y,x,'v',vp[y,x].tolist(),'c7',c[y,x].tolist(),'c6',c6[y,x].tolist())
