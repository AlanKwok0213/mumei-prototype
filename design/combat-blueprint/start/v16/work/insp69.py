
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
c=load('comp9_european.png'); H,W=c.shape[:2]
v=load(R+'v15/chars/char_v15_european.png'); vp=np.zeros_like(c); vp[40:]=v
vr=vp[...,:3]
yy=np.arange(H)[:,None]*np.ones((1,W))
raw=(vr.mean(2)<70)&(vp[...,3]>200)&(yy<0.27*H)&(vr.max(2)-vr.min(2)<40)
m15=fill_holes(biggest(raw).astype(np.uint8))>0
vis=c.copy()
vis[m15,:3]=vis[m15,:3]*0.5+np.array([0,255,0])*0.5
vis[raw,:3]=[255,0,0]
al=vis[...,3:]/255; t=vis[...,:3]*al+np.array([236,228,206])*(1-al)
im=Image.fromarray(t.clip(0,255).astype(np.uint8)).crop((0,0,W,300)); im.save('insp69.png')
print(raw.sum(), m15.sum())
