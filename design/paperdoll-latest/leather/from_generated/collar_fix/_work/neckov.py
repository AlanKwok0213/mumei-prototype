import sys
sys.path.insert(0,'_work')
import assemble as A
import numpy as np
from PIL import Image
P,L=A.load()
for i in (0,4,8,12):
    body=dict(A.rig.posed(P,i))
    le=A.posed_leather(P,L,i)
    j=np.array(le['ljer'])[...,3]>40
    neck=np.array(body['neck'])[...,3]>40
    head=np.array(body['head'])[...,3]>40
    print(i,'neck overlap jerkin',(neck&j).sum(),'head overlap',(head&j).sum())
    vis=np.full((768,768,3),230,np.uint8)
    vis[j]=(120,70,40)
    vis[neck]=(240,200,180)
    vis[neck&j]=(255,0,0)
    vis[head]=(230,190,170)
    vis[head&j]=(255,0,255)
    Image.fromarray(vis).crop((320,100,470,220)).resize((450,360),Image.NEAREST).save(f'collar_fix/_work/neckov_{i:02d}.png')
# no neck render
ims=[]
for i in (0,):
    body=dict(A.rig.posed(P,i))
    le=A.posed_leather(P,L,i)
    layers=[]
    for n in A.ORDER:
        if n in ('neck',):
            continue
        layers.append((n, le[n] if n in le else body[n]))
    im,c=A.rig.layers.composite(layers,bg=(242,242,242,255))
    im.convert('RGB').crop((320,100,470,220)).resize((450,360),Image.LANCZOS).save('collar_fix/_work/noneck_00.png')
print('done')
