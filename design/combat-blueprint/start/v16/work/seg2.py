
from PIL import Image
import numpy as np, cv2
R='/workspace/mumei-combat-blueprint/start/'
def load(p): return np.asarray(Image.open(p).convert('RGBA')).astype(np.float32)
cells=[]
for k in ['japanese','european','chinese']:
    b=load(R+f'v15/chars/char_v15_{k}.png'); H=b.shape[0]
    wa=np.load(f'wa_{k}.npy'); wmk=np.load(f'mk13_{k}.npy')
    rgb=b[...,:3]; A=b[...,3]
    al=A/255
    base=(rgb*al[...,None]+np.array([150,150,150])*(1-al[...,None]))
    # v15 dark components in head
    dark=((rgb.max(2)<55)&(A>200)).astype(np.uint8); dark[int(H*0.25):]=0
    n,lab,st,cen=cv2.connectedComponentsWithStats(dark,8)
    info=[(tuple(int(v) for v in st[i,:4]),int(st[i,4])) for i in range(1,n) if st[i,4]>200]
    print(k,'v15 dark comps',info)
    vis=base.copy()
    vis[wmk>0.5]=vis[wmk>0.5]*0.5+np.array([0,255,0])*0.5
    # contour of warped v13 alpha
    aa=(wa[...,3]>128).astype(np.uint8)
    cont=cv2.morphologyEx(aa,cv2.MORPH_GRADIENT,np.ones((3,3),np.uint8))
    vis[cont>0]=[255,0,255]
    # contour of v15 alpha
    ab=(A>128).astype(np.uint8)
    cont2=cv2.morphologyEx(ab,cv2.MORPH_GRADIENT,np.ones((3,3),np.uint8))
    vis[cont2>0]=[0,255,255]
    im=Image.fromarray(vis.clip(0,255).astype(np.uint8))
    h=int(H*0.34); c=im.crop((0,0,b.shape[1],h))
    cells.append(c)
    # also show warped v13 alone with mask overlay
    al2=wa[...,3:]/255
    v2=(wa[...,:3]*al2+np.array([150,150,150])*(1-al2))
    v2[wmk>0.5]=v2[wmk>0.5]*0.5+np.array([0,255,0])*0.5
    cells.append(Image.fromarray(v2.clip(0,255).astype(np.uint8)).crop((0,0,b.shape[1],h)))
W=sum(c.width+6 for c in cells); Hh=max(c.height for c in cells)
o=Image.new('RGB',(W,Hh),(255,255,255)); x=0
for c in cells: o.paste(c,(x,0)); x+=c.width+6
o.save('seg2.png'); print(o.size)
