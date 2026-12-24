
from PIL import Image
import numpy as np, cv2, sys
R='/workspace/mumei-combat-blueprint/start/'
tag=sys.argv[1]
CUT={'japanese':0.30,'european':0.27,'chinese':0.27}
cells=[]
for k,cf in CUT.items():
    v=np.asarray(Image.open(R+f'v15/chars/char_v15_{k}.png').convert('RGBA')).astype(np.float32)
    c=np.asarray(Image.open(f'comp6_{k}.png').convert('RGBA')).astype(np.float32)
    vp=np.zeros_like(c); vp[40:]=v
    H,W=c.shape[:2]
    hood=np.load(f'p6_hood_{k}.npy'); opening=np.load(f'p6_open_{k}.npy')
    wa=np.load(f'p6_wa_{k}.npy')
    rgb=wa[...,:3]; sat=rgb.max(2)-rgb.min(2)
    # hood pixels that are cloth or hood ink adjacent to cloth; exclude v13 mask pixels that leaked into 'hood'
    cloth=hood&(sat>45)
    ink=hood&(sat<=45)&(cv2.dilate(cloth.astype(np.uint8),np.ones((5,5),np.uint8))>0)&(rgb.max(2)<80)
    src=cloth|ink
    # also include semi-transparent hood edge pixels
    out=vp.copy()
    hf=cv2.GaussianBlur(src.astype(np.float32),(0,0),0.8)
    for ch in range(3):
        out[...,ch]=vp[...,ch]*(1-hf)+wa[...,ch]*hf
    out[...,3]=np.where(hf>0.01, np.maximum(vp[...,3]*(1-hf), wa[...,3]*hf), vp[...,3])
    # remove v15 hair outside hood silhouette above cutoff: pixels above yc not in hood silhouette and not in opening
    yy=np.arange(H)[:,None]*np.ones((1,W)); yc=cf*v.shape[0]+PAD if (PAD:=40) else 0
    sil=cv2.morphologyEx((wa[...,3]>40).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
    inv=(1-sil).astype(np.uint8); m2=np.zeros((H+2,W+2),np.uint8); cv2.floodFill(inv,m2,(0,0),0); sil=(sil|inv)>0
    outside=(yy<yc)&~sil&(hf<0.01)
    out[...,3]=np.where(outside,0,out[...,3])
    Image.fromarray(out.clip(0,255).astype(np.uint8),'RGBA').save(f'{tag}_{k}.png')
    h=int(H*0.34)
    for bgc in [(255,0,255),(236,228,206)]:
        al=out[...,3:]/255
        t=out[...,:3]*al+np.array(bgc)*(1-al)
        cells.append(Image.fromarray(t.clip(0,255).astype(np.uint8)).crop((0,0,W,h)))
W=sum(c.width+6 for c in cells); Hh=max(c.height for c in cells)
o=Image.new('RGB',(W,Hh),(128,128,128)); x=0
for c in cells: o.paste(c,(x,0)); x+=c.width+6
o.save(f'{tag}_heads.png')
