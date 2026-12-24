
from PIL import Image
import numpy as np, cv2
R='/workspace/mumei-combat-blueprint/start/'
def load(p): return np.asarray(Image.open(p).convert('RGBA')).astype(int)
k='chinese'
c4=load(f'comp4_{k}.png'); v15=load(R+f'v15/chars/char_v15_{k}.png'); wa=np.load(f'wa_{k}.npy')
mk=np.load(f'mk13_{k}.npy')
print('mk',mk.shape,mk.dtype,mk.min(),mk.max())
# find purple pixels in c4 head
reg=c4[:300]
rgb=reg[...,:3]; al=reg[...,3]
pur=(rgb[...,0]>rgb[...,1]+15)&(rgb[...,2]>rgb[...,1]+15)&(al>10)
ys,xs=np.where(pur)
print('purple count',len(ys))
# cluster by rows
for i in np.linspace(0,len(ys)-1,25).astype(int):
    y,x=ys[i],xs[i]
    print(y,x,'c4',c4[y,x].tolist(),'v15',v15[y,x].tolist(),'wa',np.round(wa[y,x]).tolist(),'mk',round(float(mk[y,x]),2))
