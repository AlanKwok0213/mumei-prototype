
import os, sys
os.chdir('/workspace/paperdoll_1228/leather_parts_1230/from_generated')
sys.path.insert(0,'_work')
import assemble as A
import numpy as np
from PIL import Image
P,L=A.load()
j=np.array(Image.open('collar_pants_fix/_work/jerkin_hk.png').convert('RGBA'))
ov=np.array(Image.open('collar_pants_fix/_work/collar_over_hk.png').convert('RGBA'))
L=dict(L)
L['ljer']=Image.fromarray(j)
L['lcol']=Image.fromarray(ov)
body=dict(A.rig.posed(P,0))
le=A.posed_leather(P,L,0)
Q=dict(P); Q['torso']=L['lcol']
le['lcol']=dict(A.rig.posed(Q,0))['torso']
print('keys body', sorted(body.keys()))
print('keys le', sorted(le.keys()))
def comp(im):
    im=np.array(im.convert('RGBA'))
    bg=np.full(im.shape[:2]+(3,),235,np.uint8)
    al=im[...,3:4].astype(np.float32)/255
    return (im[...,:3].astype(np.float32)*al+bg*(1-al)).astype(np.uint8)
names=['torso','ljer','neck','head','uaL','lcol']
ims=[]
for n in names:
    srcim = le[n] if n in le else body[n]
    arr=np.array(srcim.convert('RGBA'))
    ys,xs=np.where(arr[...,3]>20)
    print(n, 'bbox', xs.min(), xs.max(), ys.min(), ys.max() if len(xs) else None)
    ims.append(comp(srcim)[100:280, 330:500])
gap=np.full((180,4,3),30,np.uint8)
row=ims[0]
for p in ims[1:]:
    row=np.concatenate([row,gap,p],1)
Image.fromarray(row).resize((row.shape[1]*2,row.shape[0]*2), Image.NEAREST).save('collar_pants_fix/_work/view/layers0.png')
