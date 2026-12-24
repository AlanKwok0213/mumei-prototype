
from PIL import Image
import numpy as np, cv2, sys
R='/workspace/mumei-combat-blueprint/start/'
def load(p): return np.asarray(Image.open(p).convert('RGBA')).astype(np.float32)
sig=float(sys.argv[1])
c=load('comp9_european.png'); H,W=c.shape[:2]
rgb=c[...,:3]
yy=np.arange(H)[:,None]*np.ones((1,W))
dark=(rgb.mean(2)<75)&(c[...,3]>200)&(yy<135)&(rgb.max(2)-rgb.min(2)<45)
# remove small bits
dark=cv2.morphologyEx(dark.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3),np.uint8))>0
# eyes excluded
v=load(R+'v15/chars/char_v15_european.png'); vp=np.zeros_like(c); vp[40:]=v
eyes=cv2.dilate(((vp[...,:3].min(2)>170)&(vp[...,3]>200)&(yy<300)).astype(np.uint8),np.ones((11,11),np.uint8))>0
dark=dark&~eyes
wgt=dark.astype(np.float32)
num=cv2.GaussianBlur(rgb*wgt[...,None],(0,0),sig)
den=cv2.GaussianBlur(wgt,(0,0),sig)[...,None]
smooth=num/np.maximum(den,1e-3)
zone=cv2.erode(dark.astype(np.uint8),np.ones((3,3),np.uint8))>0
zf=cv2.GaussianBlur(zone.astype(np.float32),(0,0),1.0)
fade=np.clip((135-yy)/8,0,1)
zf=zf*np.maximum(fade,0)
out=c.copy(); out[...,:3]=rgb*(1-zf[...,None])+smooth*zf[...,None]
Image.fromarray(out.clip(0,255).astype(np.uint8),'RGBA').save(f'comp13_european.png')
print('dark',dark.sum())
vis=c.copy(); vis[dark]=[0,255,0,255]
al=vis[...,3:]/255; t=vis[...,:3]*al+np.array([236,228,206])*(1-al)
Image.fromarray(t.clip(0,255).astype(np.uint8)).crop((0,0,W,300)).save('comp13_dark.png')
