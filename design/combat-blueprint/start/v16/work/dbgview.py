
from PIL import Image
import numpy as np, cv2
R='/workspace/mumei-combat-blueprint/start/'
def load(p): return np.asarray(Image.open(p).convert('RGBA')).astype(np.float32)
CUT={'japanese':0.30,'european':0.27,'chinese':0.27}
def fill_holes(m):
    inv=(1-m).astype(np.uint8); m2=np.zeros((m.shape[0]+2,m.shape[1]+2),np.uint8)
    cv2.floodFill(inv,m2,(0,0),0)
    return (m|inv).astype(np.uint8)
ims=[]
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
    hood=op & ~opening & (yy<yc)
    n,lab,st,_=cv2.connectedComponentsWithStats(hood.astype(np.uint8),8)
    i=1+np.argmax(st[1:,4]); hood=lab==i
    dbg=np.zeros((H,W,3),np.uint8); dbg[:]=[80,80,80]
    dbg[op]=[20,20,20]
    dbg[hood]=[60,90,220]; dbg[opening]=[40,200,40]
    o=load(f'dbg_{k}.png')
    h=int(H*0.36)
    ims.append(Image.fromarray(dbg).crop((0,0,W,h)))
    np.save(f'hood_{k}.npy',hood); np.save(f'open_{k}.npy',opening)
    # where wa opaque but output transparent, above yc
    lost=(wa[...,3]>128)&(o[...,3]<128)&(yy<yc)
    print(k,'lost',lost.sum(), 'hood&lost',(lost&hood).sum(),'open&lost',(lost&opening).sum())
W=sum(i.width for i in ims); o=Image.new('RGB',(W,max(i.height for i in ims))); x=0
for i in ims: o.paste(i,(x,0)); x+=i.width
o.save('dbgview.png')
