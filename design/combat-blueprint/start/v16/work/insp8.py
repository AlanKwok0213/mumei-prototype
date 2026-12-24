
from PIL import Image
import numpy as np, cv2
R='/workspace/mumei-combat-blueprint/start/'
def load(p): return np.asarray(Image.open(p).convert('RGBA')).astype(int)
k='chinese'
c4=load(f'comp4_{k}.png'); v15=load(R+f'v15/chars/char_v15_{k}.png'); wa=np.load(f'wa_{k}.npy').astype(int); mk=np.load(f'mk13_{k}.npy')
# right eye of chinese: find white pixels in v15
w=(v15[...,:3].min(2)>170)&(v15[...,3]>200)
w[300:]=False
ys,xs=np.where(w)
print('white bbox',xs.min(),xs.max(),ys.min(),ys.max())
# right eye = larger x
rx=xs[xs> (xs.min()+xs.max())/2]
print('right eye x',rx.min(),rx.max())
for y in range(ys.min()-4, ys.max()+8, 2):
    row=[]
    for x in range(rx.min()-4, rx.max()+5, 2):
        d=np.abs(c4[y,x]-v15[y,x]).sum()
        row.append('X' if d>40 else '.')
    print(y,''.join(row))
# print some changed pixels
for y in range(ys.min()-2, ys.max()+6):
  for x in range(rx.min()-3, rx.max()+4):
    if np.abs(c4[y,x]-v15[y,x]).sum()>40:
        print(y,x,'c4',c4[y,x].tolist(),'v15',v15[y,x].tolist(),'wa',wa[y,x].tolist(),'mk',int(mk[y,x]))
