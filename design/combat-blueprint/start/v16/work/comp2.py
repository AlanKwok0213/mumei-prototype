
from PIL import Image, ImageDraw
import numpy as np, cv2, sys
R='/workspace/mumei-combat-blueprint/start/'
def load(p): return np.asarray(Image.open(p).convert('RGBA')).astype(np.float32)
tag=sys.argv[1]
CUT={'japanese':0.30,'european':0.27,'chinese':0.27}
def fill_holes(m):
    inv=(1-m).astype(np.uint8); m2=np.zeros((m.shape[0]+2,m.shape[1]+2),np.uint8)
    cv2.floodFill(inv,m2,(0,0),0)
    return (m|inv).astype(np.uint8)
cells=[]
for k,cf in CUT.items():
    b=load(R+f'v15/chars/char_v15_{k}.png'); H,W=b.shape[:2]
    wa=np.load(f'wa_{k}.npy'); mk=np.load(f'mk13_{k}.npy')>0.5
    rgb=wa[...,:3]; A=wa[...,3]
    r,g,bl=rgb[...,0],rgb[...,1],rgb[...,2]
    skin=(r>g+18)&(g>bl+5)&(r>95)
    yy=np.arange(H)[:,None]*np.ones((1,W)); yc=cf*H
    op=A>40
    near=cv2.dilate(mk.astype(np.uint8),np.ones((61,61),np.uint8))>0
    opening=mk | (skin & near & (yy<yc+40))
    opening=cv2.morphologyEx(opening.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((7,7),np.uint8))
    opening=fill_holes(opening)>0
    sil=fill_holes((op).astype(np.uint8))>0
    hood=op & ~opening & (yy<yc)
    n,lab,st,_=cv2.connectedComponentsWithStats(hood.astype(np.uint8),8)
    i=1+np.argmax(st[1:,4]); hood=lab==i
    hf=cv2.GaussianBlur(hood.astype(np.float32),(0,0),0.8)
    out=b.copy()
    kill=(yy<yc)&(~hood)&(~opening)
    out[...,3]=np.where(kill,0,out[...,3])
    for ch in range(3):
        out[...,ch]=out[...,ch]*(1-hf)+rgb[...,ch]*hf
    out[...,3]=np.where(hf>0.01, np.maximum(out[...,3]*(1-hf), A*hf), out[...,3])
    # debug map
    dbg=np.zeros((H,W,3),np.uint8); dbg[:]=[80,80,80]
    dbg[hood]=[60,90,220]; dbg[opening]=[40,200,40]; dbg[kill]=[220,40,40]
    Image.fromarray(out.clip(0,255).astype(np.uint8),'RGBA').save(f'{tag}_{k}.png')
    h=int(H*0.36)
    for im in [out, np.dstack([dbg,np.full((H,W),255,np.float32)])]:
        al=im[...,3:]/255
        for bg in [(20,22,30)]:
            t=im[...,:3]*al+np.array(bg)*(1-al)
            cells.append(Image.fromarray(t.clip(0,255).astype(np.uint8)).crop((0,0,W,h)))
    al=out[...,3:]/255
    t=out[...,:3]*al+np.array([236,228,206])*(1-al)
    cells.append(Image.fromarray(t.clip(0,255).astype(np.uint8)).crop((0,0,W,h)))
W=sum(c.width+6 for c in cells); Hh=max(c.height for c in cells)
o=Image.new('RGB',(W,Hh),(128,128,128)); x=0
for c in cells: o.paste(c,(x,0)); x+=c.width+6
o.save(f'{tag}_heads.png')
