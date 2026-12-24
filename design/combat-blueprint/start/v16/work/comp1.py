
from PIL import Image, ImageDraw
import numpy as np, cv2
R='/workspace/mumei-combat-blueprint/start/'
def load(p): return np.asarray(Image.open(p).convert('RGBA')).astype(np.float32)
CUT={'japanese':0.30,'european':0.27,'chinese':0.27}
res={}
for k,cf in CUT.items():
    b=load(R+f'v15/chars/char_v15_{k}.png'); H,W=b.shape[:2]
    wa=np.load(f'wa_{k}.npy')
    mk=np.load(f'mk13_{k}.npy')>0.5
    rgb=wa[...,:3]; A=wa[...,3]
    r,g,bl=rgb[...,0],rgb[...,1],rgb[...,2]
    skin=(r>g+18)&(g>bl+5)&(r>95)
    yy=np.arange(H)[:,None]*np.ones((1,W))
    yc=cf*H
    op=A>40
    opening=mk.copy()
    # skin inside opening: skin pixels reachable from mask within head
    near=cv2.dilate(mk.astype(np.uint8),np.ones((61,61),np.uint8))>0
    opening |= skin & near & (yy<yc+40)
    opening=cv2.morphologyEx(opening.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((7,7),np.uint8))>0
    hood=op & ~opening & (yy<yc)
    # keep only components connected to hood top
    n,lab,st,_=cv2.connectedComponentsWithStats(hood.astype(np.uint8),8)
    top=lab[np.where(hood.any(1))[0].min()+3]
    vals,cnt=np.unique(top[top>0],return_counts=True)
    hood=lab==vals[np.argmax(cnt)]
    # smooth
    hf=cv2.GaussianBlur(hood.astype(np.float32),(0,0),0.8)
    hf*=np.clip(A/255*1.2,0,1)
    out=b.copy()
    # erase protruding v15 parts above cutoff outside hood
    outside=(yy<yc)&~hood&(yy< np.where(hood.any(1))[0].min()+ (yc- np.where(hood.any(1))[0].min()) )
    # simply: above cutoff, outside hood -> transparent, but only where not... keep nothing
    kill=(yy<yc)&(~hood)
    out[...,3]=np.where(kill,0,out[...,3])
    for ch in range(4):
        src=wa[...,ch] if ch<3 else A
        out[...,ch]=out[...,ch]*(1-hf)+src*hf
    # alpha outside hood above cutoff already 0, but hood alpha from src
    res[k]=out
    Image.fromarray(out.clip(0,255).astype(np.uint8),'RGBA').save(f'comp1_{k}.png')
# view on dark and light
cells=[]
for k in res:
    c=res[k]
    for bg in [(20,22,30),(236,228,206)]:
        t=np.zeros(c.shape[:2]+(3,)); al=c[...,3:]/255
        t=c[...,:3]*al+np.array(bg)*(1-al)
        im=Image.fromarray(t.clip(0,255).astype(np.uint8)); h=int(im.height*0.36)
        cells.append(im.crop((0,0,im.width,h)))
W=sum(c.width+6 for c in cells); Hh=max(c.height for c in cells)
o=Image.new('RGB',(W,Hh),(128,128,128)); x=0
for c in cells: o.paste(c,(x,0)); x+=c.width+6
o.save('comp1_heads.png')
