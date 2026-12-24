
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

def nearest_fill(img, target, source):
    srcm=source.astype(np.uint8)
    inv=(1-srcm).astype(np.uint8)
    d,lbl=cv2.distanceTransformWithLabels(inv,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL)
    ys,xs=np.where(srcm>0); lab_int=lbl[srcm>0]
    lut=np.zeros((lbl.max()+1,2),np.int32); lut[lab_int,0]=ys; lut[lab_int,1]=xs
    ny=lut[lbl,...,0]; nx=lut[lbl,...,1]
    out=img.copy()
    out[target,:3]=img[ny[target],nx[target],:3]
    out[target,3]=255
    return out

# ---------- japanese ----------
c=load('comp6_japanese.png'); H,W=c.shape[:2]
rgb=c[...,:3]
skin=(rgb[...,0]>140)&(rgb[...,0]>rgb[...,2]+40)&(rgb[...,1]>rgb[...,2]+15)&(c[...,3]>100)
skin[125:]=False
skin=cv2.dilate(skin.astype(np.uint8),np.ones((3,3),np.uint8))>0
skin[125:]=False
# source: mask pixels, dark
g=rgb.mean(2)
masksrc=(g<60)&(c[...,3]>240)&(np.arange(H)[:,None]>110)&(np.arange(H)[:,None]<200)
out=nearest_fill(c, skin, masksrc)
# chin gap: low alpha inside silhouette near chin
wa=np.load('p6_wa_japanese.npy')
sil=fill_holes((wa[...,3]>40).astype(np.uint8))>0
inner=cv2.erode(sil.astype(np.uint8),np.ones((7,7),np.uint8))>0
yy=np.arange(H)[:,None]
hole=inner&(out[...,3]<160)&(yy<0.28*H)
out[hole,:3]=[14,17,22]; out[hole,3]=255
print('jp skin',skin.sum(),'hole',hole.sum())
Image.fromarray(out.clip(0,255).astype(np.uint8),'RGBA').save('comp9_japanese.png')

# ---------- european hair ----------
c=load('comp7_european.png'); H,W=c.shape[:2]
v=load(R+'v15/chars/char_v15_european.png'); vp=np.zeros_like(c); vp[40:]=v
vr=vp[...,:3]
yy=np.arange(H)[:,None]*np.ones((1,W))
m15=biggest((vr.mean(2)<70)&(vp[...,3]>200)&(yy<0.27*H)&(vr.max(2)-vr.min(2)<40))
m15=fill_holes(m15.astype(np.uint8))>0
eyes=cv2.dilate(((vr.min(2)>170)&(vp[...,3]>200)).astype(np.uint8),np.ones((7,7),np.uint8))>0
g=cv2.cvtColor(c[...,:3].astype(np.uint8),cv2.COLOR_RGB2GRAY)
th=cv2.morphologyEx(g,cv2.MORPH_TOPHAT,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9)))
inner_m=cv2.erode(m15.astype(np.uint8),np.ones((3,3),np.uint8))>0
strand=(th>10)&(g<100)&inner_m&~eyes&(c[...,3]>200)
strand=cv2.dilate(strand.astype(np.uint8),np.ones((3,3),np.uint8))>0
strand=strand&inner_m&~eyes
print('eu strand',strand.sum(),'m15',m15.sum())
bgr=cv2.cvtColor(c[...,:3].clip(0,255).astype(np.uint8),cv2.COLOR_RGB2BGR)
inp=cv2.inpaint(bgr,strand.astype(np.uint8)*255,4,cv2.INPAINT_TELEA)
out=c.copy(); out[...,:3]=cv2.cvtColor(inp,cv2.COLOR_BGR2RGB)
# holes
wa=np.load('p6_wa_european.npy')
sil=fill_holes((wa[...,3]>40).astype(np.uint8))>0
inner=cv2.erode(sil.astype(np.uint8),np.ones((7,7),np.uint8))>0
hole=inner&(out[...,3]<128)&(yy<0.28*H)
out[hole,:3]=[16,19,23]; out[hole,3]=255
print('eu hole',hole.sum())
Image.fromarray(out.clip(0,255).astype(np.uint8),'RGBA').save('comp9_european.png')

# ---------- chinese ----------
c=load('comp7_chinese.png'); H,W=c.shape[:2]
yy=np.arange(H)[:,None]*np.ones((1,W))
out=c.copy()
wa=np.load('p6_wa_chinese.npy')
sil=fill_holes((wa[...,3]>40).astype(np.uint8))>0
inner=cv2.erode(sil.astype(np.uint8),np.ones((7,7),np.uint8))>0
hole=inner&(out[...,3]<128)&(yy<0.28*H)
out[hole,:3]=[16,19,23]; out[hole,3]=255
print('cn hole',hole.sum())
Image.fromarray(out.clip(0,255).astype(np.uint8),'RGBA').save('comp9_chinese.png')
