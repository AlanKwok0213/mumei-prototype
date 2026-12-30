import sys
sys.path.insert(0,'_work')
import assemble as A
import numpy as np
from PIL import Image
P,L=A.load()
for i in (0,4,8,12):
    body=dict(A.rig.posed(P,i))
    le=A.posed_leather(P,L,i)
    j=np.array(le['ljer'])[...,3]>20
    arm=np.zeros_like(j)
    for n in ('uaL','faL','lbrL','haL'):
        arm |= np.array(body[n] if n in body else le[n])[...,3]>20
    print(i,'jerkin px',j.sum(),'covered by near arm',(j&arm).sum())
    # render jerkin alone over body torso without arms
    layers=[]
    for n in A.ORDER:
        if n in ('uaL','faL','lbrL','haL','uaR','faR','lbrR','haR'): continue
        layers.append((n, le[n] if n in le else body[n]))
    im,c=A.rig.layers.composite(layers,bg=(242,242,242,255))
    im.convert('RGB').crop((300,110,430,260)).resize((390,450),Image.LANCZOS).save(f'collar_fix/_work/noarm_{i:02d}.png')
    # jerkin alpha vs arm
    vis=np.full(j.shape+(3,),242,np.uint8)
    vis[j]=[120,70,40]; vis[arm]=[200,180,170]; vis[j&arm]=[255,0,0]
    Image.fromarray(vis).crop((300,110,430,260)).resize((390,450),Image.NEAREST).save(f'collar_fix/_work/mask_{i:02d}.png')
