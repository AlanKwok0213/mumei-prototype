
from PIL import Image
import numpy as np, cv2
def fill_holes(m):
    inv=(1-m).astype(np.uint8); m2=np.zeros((m.shape[0]+2,m.shape[1]+2),np.uint8)
    cv2.floodFill(inv,m2,(0,0),0)
    return (m|inv).astype(np.uint8)
def biggest(m):
    n,lab,st,_=cv2.connectedComponentsWithStats(m.astype(np.uint8),8)
    i=1+np.argmax(st[1:,4]); return lab==i
cells=[]
for k in ['japanese','european','chinese']:
    wa=np.load(f'wap_{k}.npy'); H,W=wa.shape[:2]
    rgb=wa[...,:3]; A=wa[...,3]
    V=rgb.max(2)
    h=int(H*0.28)
    dark=((V<75)&(A>150)).astype(np.uint8); dark[h:]=0
    dark=cv2.morphologyEx(dark,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
    m=fill_holes(biggest(dark))>0
    al=A/255
    vis=rgb*al[...,None]+np.array([170,170,170])*(1-al[...,None])
    c=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_GRADIENT,np.ones((3,3),np.uint8)); vis[c>0]=[0,255,0]
    im=Image.fromarray(vis[:h].clip(0,255).astype(np.uint8)); cells.append(im.resize((W*2,h*2)))
    print(k, cv2.boundingRect(m.astype(np.uint8)))
o=Image.new('RGB',(sum(c.width+6 for c in cells),max(c.height for c in cells)),'white'); x=0
for c in cells: o.paste(c,(x,0)); x+=c.width+6
o.save('insp17.png')
