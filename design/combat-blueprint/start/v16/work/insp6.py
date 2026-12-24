
from PIL import Image
import numpy as np, cv2
R='/workspace/mumei-combat-blueprint/start/'
def load(p): return np.asarray(Image.open(p).convert('RGBA')).astype(np.float32)
def fill_holes(m):
    inv=(1-m).astype(np.uint8); m2=np.zeros((m.shape[0]+2,m.shape[1]+2),np.uint8)
    cv2.floodFill(inv,m2,(0,0),0)
    return (m|inv).astype(np.uint8)
cells=[]
for k in ['japanese','european','chinese']:
    b=load(R+f'v15/chars/char_v15_{k}.png'); H,W=b.shape[:2]
    rgb=b[...,:3]; A=b[...,3]
    al=A/255
    base=(rgb*al[...,None]+np.array([150,150,150])*(1-al[...,None]))
    # v15 mask: dark pixels in head, excluding hair? hair is dark too.
    dark=((rgb.max(2)<60)&(A>200)).astype(np.uint8); dark[int(H*0.25):]=0
    n,lab,st,_=cv2.connectedComponentsWithStats(dark,8)
    info=[(i,tuple(int(v) for v in st[i,:4]),int(st[i,4])) for i in range(1,n) if st[i,4]>150]
    print(k,info)
    wmk=np.load(f'mk13_{k}.npy')
    vis=base.copy()
    vis[wmk>0.5]=vis[wmk>0.5]*0.6+np.array([0,200,0])*0.4
    cont=cv2.morphologyEx((wmk>0.5).astype(np.uint8),cv2.MORPH_GRADIENT,np.ones((3,3),np.uint8))
    vis[cont>0]=[0,255,0]
    # outline v15 dark components in red/cyan
    for i,_,_ in info:
        c=cv2.morphologyEx((lab==i).astype(np.uint8),cv2.MORPH_GRADIENT,np.ones((3,3),np.uint8))
        vis[c>0]=[255,0,0]
    h=int(H*0.3)
    im=Image.fromarray(vis.clip(0,255).astype(np.uint8)).crop((0,0,W,h))
    cells.append(im.resize((im.width*2,im.height*2)))
o=Image.new('RGB',(sum(c.width+6 for c in cells),max(c.height for c in cells)),'white'); x=0
for c in cells: o.paste(c,(x,0)); x+=c.width+6
o.save('insp6.png'); print(o.size)
