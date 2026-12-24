
from PIL import Image
import numpy as np, cv2
R='/workspace/mumei-combat-blueprint/start/'
def load(p): return np.asarray(Image.open(p).convert('RGBA')).astype(int)
ims=[]
for k in ['japanese','european','chinese']:
    c=load(f'comp15_{k}.png')
    w=np.load(f'p6_wa_{k}.npy').astype(int)
    d=(np.abs(c[...,:3]-w[...,:3]).sum(2)>60)&(w[...,3]>200)&(c[...,3]>100)
    d[340:]=False
    vis=np.zeros(c.shape[:2]+(3,),np.uint8)
    al=c[...,3:4]/255
    vis=(c[...,:3]*al+np.array([255,0,255])*(1-al)).astype(np.uint8)
    vis[d]=(0,255,0)
    print(k,'diff from wa in head',d.sum())
    n,lab,st,_=cv2.connectedComponentsWithStats(d.astype(np.uint8))
    for i in np.argsort(-st[1:,4])[:8]+1: print('   ',st[i].tolist())
    ims.append(Image.fromarray(vis[:340]).resize((vis.shape[1]*2,680),Image.NEAREST))
o=Image.new('RGB',(sum(i.width for i in ims),680)); x=0
for i in ims: o.paste(i,(x,0)); x+=i.width
o.save('insp98.png')
