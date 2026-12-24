
from PIL import Image
import numpy as np, cv2
R='/workspace/mumei-combat-blueprint/start/'
def load(p): return np.asarray(Image.open(p).convert('RGBA')).astype(np.float32)
def fill_holes(m):
    inv=(1-m).astype(np.uint8); m2=np.zeros((m.shape[0]+2,m.shape[1]+2),np.uint8)
    cv2.floodFill(inv,m2,(0,0),0)
    return (m|inv).astype(np.uint8)
def biggest(m):
    n,lab,st,_=cv2.connectedComponentsWithStats(m.astype(np.uint8),8)
    i=1+np.argmax(st[1:,4]); return lab==i
c=load('comp7_european.png'); H,W=c.shape[:2]
v=load(R+'v15/chars/char_v15_european.png'); vp=np.zeros_like(c); vp[40:]=v
vr=vp[...,:3]
yy=np.arange(H)[:,None]*np.ones((1,W))
m15=biggest((vr.mean(2)<70)&(vp[...,3]>200)&(yy<0.27*H)&(vr.max(2)-vr.min(2)<40))
m15=fill_holes(m15.astype(np.uint8))>0
ys,xs=np.where(m15)
print('mask bbox',xs.min(),xs.max(),ys.min(),ys.max())
eyes=(vr.min(2)>170)&(vp[...,3]>200)
ey=np.where(eyes.any(1))[0]; print('eyes',ey.min(),ey.max(), np.where(eyes.any(0))[0][[0,-1]])
for y in range(ys.min(), ey.min()+5, 6):
    row=np.where(m15[y])[0]
    print(y, row.min(), row.max(), ' '.join(f'{x}:'+','.join(map(str,c[y,x,:3].astype(int))) for x in range(row.min()+4,row.max()-2,12)))
