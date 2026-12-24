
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
yy=np.arange(H)[:,None]*np.ones((1,W)); xx=np.arange(W)[None,:]*np.ones((H,1))
m15=biggest((vr.mean(2)<70)&(vp[...,3]>200)&(yy<0.27*H)&(vr.max(2)-vr.min(2)<40))
m15=fill_holes(m15.astype(np.uint8))>0
eyes=cv2.dilate(((vr.min(2)>170)&(vp[...,3]>200)&(yy<300)).astype(np.uint8),np.ones((11,11),np.uint8))>0
print('eyes', np.where(eyes.any(1))[0][[0,-1]])
inner=cv2.erode(m15.astype(np.uint8),np.ones((3,3),np.uint8))>0
# smooth base: inpaint nothing; use large gaussian of mask interior colours
src=c[...,:3].copy()
wgt=(inner&~eyes).astype(np.float32)
num=cv2.GaussianBlur(src*wgt[...,None],(0,0),7)
den=cv2.GaussianBlur(wgt,(0,0),7)[...,None]
smooth=num/np.maximum(den,1e-3)
zone=inner & ~eyes & (yy<138)
zf=cv2.GaussianBlur(zone.astype(np.float32),(0,0),1.2)
# fade zone bottom
fade=np.clip((138-yy)/10,0,1)
zf=zf*fade
out=c.copy()
out[...,:3]=src*(1-zf[...,None])+smooth*zf[...,None]
Image.fromarray(out.clip(0,255).astype(np.uint8),'RGBA').save('comp12_european.png')
# also stronger: replace zone fully with smooth
out2=c.copy(); out2[...,:3]=src*(1-zone[...,None])+smooth*zone[...,None]
Image.fromarray(out2.clip(0,255).astype(np.uint8),'RGBA').save('comp12b_european.png')
