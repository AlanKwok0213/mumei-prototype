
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
    # v13 hood outer contour
    op=(wa[...,3]>128).astype(np.uint8)
    c=cv2.morphologyEx(op,cv2.MORPH_GRADIENT,np.ones((3,3),np.uint8)); vis[c>0]=[255,0,255]
    c=cv2.morphologyEx(mk.astype(np.uint8),cv2.MORPH_GRADIENT,np.ones((3,3),np.uint8)); vis[c>0]=[0,255,0]
    h=int(H*0.3)
    im=Image.fromarray(vis[:h].clip(0,255).astype(np.uint8)); cells.append(im.resize((W*2,h*2),Image.LANCZOS))
    # and v13 warped with its mask contour
    al2=wa[...,3:]/255
    v2=wa[...,:3]*al2+np.array([170,170,170])*(1-al2)
    v2[c>0]=[0,255,0]
    im=Image.fromarray(v2[:h].clip(0,255).astype(np.uint8)); cells.append(im.resize((W*2,h*2),Image.LANCZOS))
o=Image.new('RGB',(sum(c.width+6 for c in cells),max(c.height for c in cells)),'white'); x=0
for c in cells: o.paste(c,(x,0)); x+=c.width+6
o.save('insp10.png')
