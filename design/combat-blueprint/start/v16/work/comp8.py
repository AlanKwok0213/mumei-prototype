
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
cells=[]
for k,src in [('japanese','comp6'),('european','comp7'),('chinese','comp7')]:
    c=load(f'{src}_{k}.png'); H,W=c.shape[:2]
    v=load(R+f'v15/chars/char_v15_{k}.png'); vp=np.zeros_like(c); vp[40:]=v
    wa=np.load(f'p6_wa_{k}.npy')
    rgb=c[...,:3]; A=c[...,3]
    yy=np.arange(H)[:,None]*np.ones((1,W))
    # v15 mask
    vr=vp[...,:3]; vg=vr.mean(2)
    m15=biggest((vg<70)&(vp[...,3]>200)&(yy<0.27*H)&(vr.max(2)-vr.min(2)<40))
    m15=fill_holes(m15.astype(np.uint8))>0
    eyes=(vr.min(2)>170)&(vp[...,3]>200)
    eyes=cv2.dilate(eyes.astype(np.uint8),np.ones((5,5),np.uint8))>0
    # extend mask to v13 mask shape
    mk=fill_holes(biggest(cv2.warpAffine(np.load(f'mk13_{k}.npy'),np.float32([[1,0,0],[0,1,40]]),(W,H))>0.5))>0
    sil=fill_holes((wa[...,3]>40).astype(np.uint8))>0
    hood=np.load(f'p6_hood_{k}.npy')
    ext=mk & ~m15 & (yy<0.27*H) & sil
    # don't overwrite hood cloth that is already placed: hood pixels that are cloth
    ext = ext & ~(hood & (rgb.max(2)-rgb.min(2)>45) & (A>200))
    ext = ext & ~eyes
    out=c.copy()
    # colour from nearest m15 pixel
    srcm=(m15 & (A>200) & ~eyes).astype(np.uint8)
    inv=(1-srcm).astype(np.uint8)
    d,lbl=cv2.distanceTransformWithLabels(inv,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL)
    ys,xs=np.where(srcm>0); lab_int=lbl[srcm>0]
    lut=np.zeros((lbl.max()+1,2),np.int32); lut[lab_int,0]=ys; lut[lab_int,1]=xs
    ny=lut[lbl,...,0]; nx=lut[lbl,...,1]
    out[ext,:3]=c[ny[ext],nx[ext],:3]
    out[ext,3]=255
    np.save(f'c8_ext_{k}.npy',ext); np.save(f'c8_m15_{k}.npy',m15)
    Image.fromarray(out.clip(0,255).astype(np.uint8),'RGBA').save(f'comp8_{k}.png')
    print(k,'m15',m15.sum(),'ext',ext.sum(),'mk',mk.sum())
    for bgc in [(255,0,255)]:
        al=out[...,3:]/255
        t=out[...,:3]*al+np.array(bgc)*(1-al)
        im=Image.fromarray(t.clip(0,255).astype(np.uint8)).crop((0,0,W,int(H*0.3)))
        cells.append(im.resize((im.width*2//2*1, im.height)))
W=sum(c.width+6 for c in cells); Hh=max(c.height for c in cells)
o=Image.new('RGB',(W,Hh),(128,128,128)); x=0
for c in cells: o.paste(c,(x,0)); x+=c.width+6
o.save('comp8_heads.png')
