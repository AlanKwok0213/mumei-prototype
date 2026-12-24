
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
    if n<2: return m>0
    i=1+np.argmax(st[1:,4]); return lab==i

# japanese: fix leftover blotches on left temple
c=load('comp9_japanese.png'); H,W=c.shape[:2]
rgb=c[...,:3]
yy=np.arange(H)[:,None]*np.ones((1,W)); xx=np.arange(W)[None,:]*np.ones((H,1))
# leftover: not blue hood, not black, in region left of mask above y 150
blue=(rgb[...,2]>rgb[...,0]+15)
dark=rgb.mean(2)<45
region=(yy>95)&(yy<150)&(xx>170)&(xx<200)
left=region & ~blue & ~dark & (c[...,3]>100)
left=cv2.dilate(left.astype(np.uint8),np.ones((3,3),np.uint8))>0
left=left & region & ~blue
print('jp left',left.sum())
src=(dark)&(c[...,3]>240)&(yy>120)&(yy<200)&(xx>195)&(xx<270)
inv=(1-src.astype(np.uint8))
d,lbl=cv2.distanceTransformWithLabels(inv,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL)
ys,xs=np.where(src); li=lbl[src]
lut=np.zeros((lbl.max()+1,2),np.int32); lut[li,0]=ys; lut[li,1]=xs
ny=lut[lbl,...,0]; nx=lut[lbl,...,1]
out=c.copy(); out[left,:3]=c[ny[left],nx[left],:3]; out[left,3]=255
Image.fromarray(out.clip(0,255).astype(np.uint8),'RGBA').save('comp10_japanese.png')

# european: smooth hair texture on mask by median within mask
c=load('comp9_european.png'); H,W=c.shape[:2]
v=load(R+'v15/chars/char_v15_european.png'); vp=np.zeros_like(c); vp[40:]=v
vr=vp[...,:3]
yy=np.arange(H)[:,None]*np.ones((1,W))
m15=biggest((vr.mean(2)<70)&(vp[...,3]>200)&(yy<0.27*H)&(vr.max(2)-vr.min(2)<40))
m15=fill_holes(m15.astype(np.uint8))>0
eyes=cv2.dilate(((vr.min(2)>170)&(vp[...,3]>200)).astype(np.uint8),np.ones((9,9),np.uint8))>0
# mask may have been modified; use dark pixels connected? use m15 but include filled holes that are dark
inner=cv2.erode(m15.astype(np.uint8),np.ones((5,5),np.uint8))>0
zone=inner & ~eyes & (yy< 175)
med=c.copy()
rgb8=c[...,:3].clip(0,255).astype(np.uint8)
for _ in range(3):
    rgb8=cv2.medianBlur(rgb8,9)
m=cv2.medianBlur(c[...,:3].clip(0,255).astype(np.uint8),15)
# blend median only where zone, feather
zf=cv2.GaussianBlur(zone.astype(np.float32),(0,0),1.5)
out=c.copy()
for ch in range(3):
    out[...,ch]=c[...,ch]*(1-zf)+m[...,ch]*zf
Image.fromarray(out.clip(0,255).astype(np.uint8),'RGBA').save('comp10_european.png')
print('eu zone',zone.sum())
