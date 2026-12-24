
from PIL import Image
import numpy as np, cv2
R='/workspace/mumei-combat-blueprint/start/'
cells=[]
for k in ['japanese','european','chinese']:
    x=np.asarray(Image.open(R+f'v13/chars/char_v13_{k}.png').convert('RGBA')).astype(int)
    rgb=x[...,:3]; a=x[...,3]
    lum=rgb.mean(2)
    m=(lum>40)&(lum<170)&(a>200)&(rgb[...,2]>rgb[...,0]-25)
    m[250:]=False
    # restrict to mask: dark region dilated
    dark=(rgb.max(2)<45)&(a>200); dark[int(x.shape[0]*0.25):]=False
    n,lab,st,_=cv2.connectedComponentsWithStats(dark.astype(np.uint8),8)
    i=1+np.argmax(st[1:,4]); mk=cv2.dilate((lab==i).astype(np.uint8),np.ones((3,3),np.uint8))
    # erode mask to interior
    mki=cv2.erode((lab==i).astype(np.uint8),np.ones((7,7),np.uint8))
    mm=m&(mki>0)
    n,lab2,st2,cen=cv2.connectedComponentsWithStats(mm.astype(np.uint8),8)
    idx=sorted(range(1,n),key=lambda i:-st2[i,4])[:4]
    print(k,'mask',tuple(int(v) for v in st[i,:4]),[(tuple(int(v) for v in st2[j,:4]),int(st2[j,4]),tuple(np.round(cen[j],1))) for j in idx])
    vis=rgb.astype(np.uint8).copy(); vis[mm]=[255,0,255]
    im=Image.fromarray(vis); 
    ys,xs=np.where(lab==i)
    c=im.crop((xs.min()-40,max(ys.min()-30,0),xs.max()+40,ys.max()+40)); c=c.resize((c.width*2,c.height*2))
    cells.append(c)
W=sum(c.width+6 for c in cells); H=max(c.height for c in cells)
o=Image.new('RGB',(W,H),(255,255,255)); X=0
for c in cells: o.paste(c,(X,0)); X+=c.width+6
o.save('slits2.png')
