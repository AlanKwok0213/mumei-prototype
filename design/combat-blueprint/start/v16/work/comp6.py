
from PIL import Image
import numpy as np, cv2, sys
R='/workspace/mumei-combat-blueprint/start/'
def load(p): return np.asarray(Image.open(p).convert('RGBA')).astype(np.float32)
tag=sys.argv[1]
PAD=40
CUT={'japanese':0.30,'european':0.27,'chinese':0.27}
def fill_holes(m):
    inv=(1-m).astype(np.uint8); m2=np.zeros((m.shape[0]+2,m.shape[1]+2),np.uint8)
    cv2.floodFill(inv,m2,(0,0),0)
    return (m|inv).astype(np.uint8)
def biggest(m):
    n,lab,st,_=cv2.connectedComponentsWithStats(m.astype(np.uint8),8)
    if n<2: return m
    i=1+np.argmax(st[1:,4]); return lab==i
def padtop(a,p):
    o=np.zeros((a.shape[0]+p,)+a.shape[1:],a.dtype); o[p:]=a; return o
cells=[]
for k,cf in CUT.items():
    b0=load(R+f'v15/chars/char_v15_{k}.png'); a0=load(R+f'v13/chars/char_v13_{k}.png')
    M=np.load(f'eye_{k}.npy').copy(); M[1,2]+=PAD
    b=padtop(b0,PAD); H,W=b.shape[:2]
    wa=cv2.warpAffine(a0,M,(W,H),flags=cv2.INTER_LINEAR)
    mk=fill_holes(biggest(cv2.warpAffine(np.load(f'mk13_{k}.npy'),np.float32([[1,0,0],[0,1,PAD]]),(W,H))>0.5))>0
    rgb=wa[...,:3]; A=wa[...,3]
    yy=np.arange(H)[:,None]*np.ones((1,W)); yc=cf*b0.shape[0]+PAD
    op=A>40
    opening=cv2.dilate(mk.astype(np.uint8),np.ones((3,3),np.uint8))>0
    hood=biggest(op & ~opening & (yy<yc))
    hole=opening & (yy<yc) & (b[...,3]<128) & (A>40)
    src=hood|hole
    hf=cv2.GaussianBlur(src.astype(np.float32),(0,0),0.8)
    out=b.copy()
    sil13=fill_holes(op.astype(np.uint8))>0
    keep = hood | opening | sil13
    kill=(yy<yc)&(~keep)
    out[...,3]=np.where(kill,0,out[...,3])
    for ch in range(3):
        out[...,ch]=out[...,ch]*(1-hf)+rgb[...,ch]*hf
    out[...,3]=np.where(hf>0.01, np.maximum(out[...,3]*(1-hf), A*hf), out[...,3])
    np.save(f'p6_hood_{k}.npy',hood); np.save(f'p6_open_{k}.npy',opening); np.save(f'p6_wa_{k}.npy',wa)
    Image.fromarray(out.clip(0,255).astype(np.uint8),'RGBA').save(f'{tag}_{k}.png')
    h=int(H*0.34)
    for bgc in [(255,0,255),(236,228,206)]:
        al=out[...,3:]/255
        t=out[...,:3]*al+np.array(bgc)*(1-al)
        cells.append(Image.fromarray(t.clip(0,255).astype(np.uint8)).crop((0,0,W,h)))
    print(k,'top',np.where((out[...,3]>20).any(1))[0][0],'hole',hole.sum(),'kill',kill.sum())
W=sum(c.width+6 for c in cells); Hh=max(c.height for c in cells)
o=Image.new('RGB',(W,Hh),(128,128,128)); x=0
for c in cells: o.paste(c,(x,0)); x+=c.width+6
o.save(f'{tag}_heads.png')
