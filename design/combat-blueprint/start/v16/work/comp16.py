
from PIL import Image
import numpy as np, cv2
def load(p): return np.asarray(Image.open(p).convert('RGBA')).astype(np.float32)
for k in ['japanese','european','chinese']:
    c=load(f'comp15_{k}.png')
    w=np.load(f'p6_wa_{k}.npy').astype(np.float32)
    H,W=c.shape[:2]
    yy=np.arange(H)[:,None]*np.ones((1,W))
    skin=lambda a:(a[...,0]>95)&(a[...,0]>a[...,2]+35)&(a[...,1]>a[...,2]+8)&(a[...,3]>100)
    cs=skin(c); ws=skin(w)
    cand=cs&~ws&(w[...,3]>200)&(yy<330)
    # exclude eye whites neighbourhood not needed (eyes not skin)
    n,lab,st,_=cv2.connectedComponentsWithStats(cand.astype(np.uint8))
    print(k,'cand',cand.sum())
    for i in np.argsort(-st[1:,4])[:10]+1: print('   ',st[i].tolist())
    out=c.copy()
    out[cand]=w[cand]
    Image.fromarray(out.clip(0,255).astype(np.uint8),'RGBA').save(f'comp16_{k}.png')
    vis=c.copy(); vis[cand,:3]=[0,255,0]
    al=vis[...,3:4]/255
    t=(vis[...,:3]*al+np.array([255,0,255])*(1-al)).clip(0,255).astype(np.uint8)
    Image.fromarray(t).crop((0,0,W,340)).resize((W*2,680),Image.NEAREST).save(f'insp100_{k}.png')
