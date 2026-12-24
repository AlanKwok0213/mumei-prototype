
from PIL import Image
import numpy as np, cv2
R='/workspace/mumei-combat-blueprint/start/'
def load(p): return np.asarray(Image.open(p).convert('RGBA')).astype(np.float32)
def fill_holes(m):
    inv=(1-m).astype(np.uint8); m2=np.zeros((m.shape[0]+2,m.shape[1]+2),np.uint8)
    cv2.floodFill(inv,m2,(0,0),0)
    return (m|inv).astype(np.uint8)
def biggest(m):
    n,lab,st,_=cv2.connectedComponentsWithStats(m.astype(np.uint8),8)
    i=1+np.argmax(st[1:,4]); return lab==i
cells=[]
for k in ['japanese','european','chinese']:
    b=load(R+f'v15/chars/char_v15_{k}.png'); H,W=b.shape[:2]
    wa=np.load(f'wa_{k}.npy')
    mk=fill_holes(biggest(np.load(f'mk13_{k}.npy')>0.5))>0
    al=b[...,3:]/255
    vis=b[...,:3]*al+np.array([170,170,170])*(1-al)
    op=(wa[...,3]>128).astype(np.uint8)
    c=cv2.morphologyEx(op,cv2.MORPH_GRADIENT,np.ones((3,3),np.uint8)); vis[c>0]=[255,0,255]
    c=cv2.morphologyEx(mk.astype(np.uint8),cv2.MORPH_GRADIENT,np.ones((3,3),np.uint8)); vis[c>0]=[0,255,0]
    ys,xs=np.where(mk); cx=(xs.min()+xs.max())//2
    im=Image.fromarray(vis.clip(0,255).astype(np.uint8)).crop((cx-110,0,cx+110,int(H*0.27)))
    cells.append(im.resize((im.width*3,im.height*3),Image.LANCZOS))
o=Image.new('RGB',(sum(c.width+6 for c in cells),max(c.height for c in cells)),'white'); x=0
for c in cells: o.paste(c,(x,0)); x+=c.width+6
o.save('insp11.png'); print(o.size)
