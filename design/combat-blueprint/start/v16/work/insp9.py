
from PIL import Image
import numpy as np, cv2
R='/workspace/mumei-combat-blueprint/start/'
def load(p): return np.asarray(Image.open(p).convert('RGBA')).astype(int)
def fill_holes(m):
    inv=(1-m).astype(np.uint8); m2=np.zeros((m.shape[0]+2,m.shape[1]+2),np.uint8)
    cv2.floodFill(inv,m2,(0,0),0)
    return (m|inv).astype(np.uint8)
def biggest(m):
    n,lab,st,_=cv2.connectedComponentsWithStats(m.astype(np.uint8),8)
    if n<2: return m
    i=1+np.argmax(st[1:,4]); return lab==i
for k in ['japanese','european','chinese']:
    b=load(R+f'v15/chars/char_v15_{k}.png'); H,W=b.shape[:2]
    wa=np.load(f'wa_{k}.npy'); A=wa[...,3]
    mk=fill_holes(biggest(np.load(f'mk13_{k}.npy')>0.5))>0
    yy=np.arange(H)[:,None]*np.ones((1,W)); yc={'japanese':0.30,'european':0.27,'chinese':0.27}[k]*H
    op=A>40
    opening=cv2.dilate(mk.astype(np.uint8),np.ones((3,3),np.uint8))>0
    hood=biggest(op & ~opening & (yy<yc))
    w=(b[...,:3].min(2)>170)&(b[...,3]>200); w[300:]=False
    print(k,'white eye px',w.sum(),'in mk',(w&mk).sum(),'in opening',(w&opening).sum(),'in hood',(w&hood).sum(),'in op',(w&op).sum())
    # raw mk
    raw=np.load(f'mk13_{k}.npy')>0.5
    print('  raw mk covers eyes',(w&raw).sum(), 'mk bbox', cv2.boundingRect(mk.astype(np.uint8)))
    # is eye inside raw?
    ys,xs=np.where(w); print('  eye centre', xs.mean().round(1), ys.mean().round(1), 'raw at centre', raw[int(ys.mean()),int(xs.mean())], 'filled', mk[int(ys.mean()),int(xs.mean())])
