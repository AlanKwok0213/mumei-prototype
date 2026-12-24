
from PIL import Image
import numpy as np, cv2
def load(p): return np.asarray(Image.open(p).convert('RGBA')).astype(np.float32)
def fill_holes(m):
    inv=(1-m).astype(np.uint8); m2=np.zeros((m.shape[0]+2,m.shape[1]+2),np.uint8)
    cv2.floodFill(inv,m2,(0,0),0)
    return (m|inv).astype(np.uint8)
for k,src in [('japanese','comp6'),('european','comp7'),('chinese','comp7')]:
    c=load(f'{src}_{k}.png'); wa=np.load(f'p6_wa_{k}.npy')
    H,W=c.shape[:2]
    sil=fill_holes((wa[...,3]>40).astype(np.uint8))>0
    yy=np.arange(H)[:,None]
    hole=sil&(c[...,3]<200)&(yy<0.32*H)
    n,lab,st,_=cv2.connectedComponentsWithStats(hole.astype(np.uint8),8)
    print(k,src,[(int(st[i,0]),int(st[i,1]),int(st[i,2]),int(st[i,3]),int(st[i,4])) for i in range(1,n) if st[i,4]>5])
    vis=c.copy(); vis[hole]=[0,255,0,255]
    al=vis[...,3:]/255; t=vis[...,:3]*al+np.array([255,0,255])*(1-al)
    im=Image.fromarray(t.clip(0,255).astype(np.uint8)).crop((0,0,W,int(0.32*H)))
    im=im.resize((im.width*2,im.height*2)); im.save(f'insp44_{k}.png')
