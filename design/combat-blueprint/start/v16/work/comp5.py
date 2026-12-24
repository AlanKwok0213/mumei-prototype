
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
    o=np.zeros((a.shape[0]+p,a.shape[1],a.shape[2]),a.dtype); o[p:]=a; return o
cells=[]
for k,cf in CUT.items():
    b0=load(R+f'v15/chars/char_v15_{k}.png')
    a0=load(R+f'v13/chars/char_v13_{k}.png')
    M=np.load(f'eye_{k}.npy').copy(); M[1,2]+=PAD
    b=padtop(b0,PAD); H,W=b.shape[:2]
    wa=cv2.warpAffine(a0,M,(W,H),flags=cv2.INTER_LINEAR)
    np.save(f'wap_{k}.npy',wa)
    rgb=wa[...,:3]; A=wa[...,3]
    hsv=cv2.cvtColor(rgb.clip(0,255).astype(np.uint8),cv2.COLOR_RGB2HSV).astype(int)
    V=hsv[...,2]; S=hsv[...,1]; Hh=hsv[...,0]
    yy=np.arange(H)[:,None]*np.ones((1,W)); yc=cf*b0.shape[0]+PAD
    op=A>40
    dark=op&(V<62)
    skin=op&(Hh>=2)&(Hh<=26)&(S>35)&(V>=85)&(rgb[...,0]>rgb[...,2]+25)
    # mask region of v13: dark pixels connected to mask; build from dark in head, biggest, fill
    dm=dark.astype(np.uint8).copy(); dm[int(yc):]=0
    dm=cv2.morphologyEx(dm,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
    m13=fill_holes(biggest(dm))>0
    m13d=cv2.dilate(m13.astype(np.uint8),np.ones((3,3),np.uint8))>0
    # hood candidate: cloth-coloured + hood ink lines, in head zone, not mask, not skin
    cand=op & ~m13d & (yy<yc+int(0.06*b0.shape[0]))
    # ink outlines of hood are dark: include dark pixels adjacent to cloth
    cloth=cand & ~dark & ~skin
    ink=cand & dark
    ink_keep=ink & (cv2.dilate(cloth.astype(np.uint8),np.ones((7,7),np.uint8))>0)
    hood=biggest(cloth|ink_keep)
    # close small gaps in hood
    hood=cv2.morphologyEx(hood.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((3,3),np.uint8))>0
    hood=hood & op & ~m13d
    hf=cv2.GaussianBlur(hood.astype(np.float32),(0,0),0.7)
    out=b.copy()
    for ch in range(3):
        out[...,ch]=out[...,ch]*(1-hf)+rgb[...,ch]*hf
    out[...,3]=np.where(hf>0.01, np.maximum(out[...,3]*(1-hf), A*hf), out[...,3])
    Image.fromarray(out.clip(0,255).astype(np.uint8),'RGBA').save(f'{tag}_{k}.png')
    np.save(f'hood5_{k}.npy',hood)
    h=int(H*0.36)
    for bgc in [(255,0,255),(236,228,206)]:
        al=out[...,3:]/255
        t=out[...,:3]*al+np.array(bgc)*(1-al)
        cells.append(Image.fromarray(t.clip(0,255).astype(np.uint8)).crop((0,0,W,h)))
    print(k,'hood px',hood.sum(), 'top row', out[0,:,3].max())
W=sum(c.width+6 for c in cells); Hh=max(c.height for c in cells)
o=Image.new('RGB',(W,Hh),(128,128,128)); x=0
for c in cells: o.paste(c,(x,0)); x+=c.width+6
o.save(f'{tag}_heads.png')
