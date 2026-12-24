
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

# japanese from comp9: fill leftover skin/brown between hood and mask on left, above the ear
c=load('comp9_japanese.png'); H,W=c.shape[:2]
rgb=c[...,:3]
yy=np.arange(H)[:,None]*np.ones((1,W)); xx=np.arange(W)[None,:]*np.ones((H,1))
blue=(rgb[...,2]>rgb[...,0]+12)&(rgb[...,2]>rgb[...,1]+8)
dark=(rgb.mean(2)<40)
region=(yy>=100)&(yy<=146)&(xx>=168)&(xx<=192)
bad=region & ~blue & ~dark & (c[...,3]>80)
bad=cv2.dilate(bad.astype(np.uint8),np.ones((3,3),np.uint8))>0
bad=bad & region & ~blue
# also brown dark pixels
brown=region & (rgb[...,0]>rgb[...,2]+15) & (rgb[...,0]>30) & ~blue
bad=bad|brown
print('jp bad',bad.sum())
src=dark&(c[...,3]>240)&(yy>120)&(yy<210)&(xx>192)&(xx<270)
inv=(1-src.astype(np.uint8))
d,lbl=cv2.distanceTransformWithLabels(inv,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL)
ys,xs=np.where(src); li=lbl[src]
lut=np.zeros((lbl.max()+1,2),np.int32); lut[li,0]=ys; lut[li,1]=xs
ny=lut[lbl,...,0]; nx=lut[lbl,...,1]
out=c.copy(); out[bad,:3]=c[ny[bad],nx[bad],:3]; out[bad,3]=255
Image.fromarray(out.clip(0,255).astype(np.uint8),'RGBA').save('comp11_japanese.png')

# european: replace hair on upper mask with smooth shading sampled from clean lower mask via vertical interpolation
c=load('comp7_european.png'); H,W=c.shape[:2]
v=load(R+'v15/chars/char_v15_european.png'); vp=np.zeros_like(c); vp[40:]=v
vr=vp[...,:3]
m15=biggest((vr.mean(2)<70)&(vp[...,3]>200)&(yy<0.27*H)&(vr.max(2)-vr.min(2)<40))
m15=fill_holes(m15.astype(np.uint8))>0
eyes=cv2.dilate(((vr.min(2)>170)&(vp[...,3]>200)).astype(np.uint8),np.ones((9,9),np.uint8))>0
inner=cv2.erode(m15.astype(np.uint8),np.ones((3,3),np.uint8))>0
# clean reference rows: just above eyes, y around 150-175? find eye top
ey=np.where(eyes.any(1))[0]
print('eye rows',ey.min(),ey.max())
out=c.copy()
Image.fromarray(c.clip(0,255).astype(np.uint8),'RGBA').save('comp11_european_base.png')
np.save('eu_inner.npy',inner); np.save('eu_eyes.npy',eyes)
