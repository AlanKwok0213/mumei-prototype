
import os, sys
os.chdir('/workspace/paperdoll_1228/leather_parts_1230/from_generated')
sys.path.insert(0,'_work')
import assemble as A
import numpy as np
from PIL import Image
ORDER_NEW = [
    "uaR","faR","lbrR","haR",
    "briefs","lpel",
    "thR","lthR",
    "shR","lshR",
    "foR","lfoR",
    "torso","ljer",
    "neck","head",
    "shL","lshL",
    "foL","lfoL",
    "thL","lthL",
    "uaL","faL","lbrL","haL",
]
P,L=A.load(); L=dict(L)
j=np.array(Image.open('collar_pants_fix/_work/jerkin_sidemask.png').convert('RGBA'))
yy,xx=np.mgrid[0:768,0:768]
ov=np.zeros_like(j)
mask=(j[...,3]>0)&(xx<384)&(yy<200)&~((j[...,0]>235)&(j[...,1]>235)&(j[...,2]>235))
ov[mask]=j[mask]
L['ljer']=Image.fromarray(j)
L['lcol']=Image.fromarray(ov)

def render(i):
    body=dict(A.rig.posed(P,i))
    le=A.posed_leather(P,L,i)
    Q=dict(P); Q['torso']=L['lcol']
    le['lcol']=dict(A.rig.posed(Q,i))['torso']
    layers=[]
    for n in list(ORDER_NEW)+['lcol']:
        layers.append((n, le[n] if n in le else body[n]))
    im,c=A.rig.layers.composite(layers,bg=(242,242,242,255))
    return np.array(im.convert('RGB'))

ims=[]
for i in (0,4,8,12):
    im=render(i)
    Image.fromarray(im).save(f'collar_pants_fix/_work/view/smf_{i:02d}.png')
    ims.append(im)
row=np.concatenate(ims,1)
Image.fromarray(row).resize((row.shape[1]//2, row.shape[0]//2), Image.LANCZOS).save('collar_pants_fix/_work/view/smf_all.png')
print('ok')
