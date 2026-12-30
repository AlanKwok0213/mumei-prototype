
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
P,L=A.load()

def render(jpath, i):
    j=np.array(Image.open(jpath).convert('RGBA'))
    yy,xx=np.mgrid[0:768,0:768]
    ov=np.zeros_like(j)
    mask=(j[...,3]>0)&(xx<384)&(yy<190)
    ov[mask]=j[mask]
    LL=dict(L)
    LL['ljer']=Image.fromarray(j)
    LL['lcol']=Image.fromarray(ov)
    body=dict(A.rig.posed(P,i))
    le=A.posed_leather(P,LL,i)
    Q=dict(P); Q['torso']=LL['lcol']
    le['lcol']=dict(A.rig.posed(Q,i))['torso']
    layers=[]
    for n in list(ORDER_NEW)+['lcol']:
        layers.append((n, le[n] if n in le else body[n]))
    im,c=A.rig.layers.composite(layers,bg=(242,242,242,255))
    return im.convert('RGB')

for i in (0,4,8,12):
    im=render('collar_pants_fix/_work/short_T.png', i)
    im.save(f'collar_pants_fix/_work/tf_{i:02d}.png')
print('ok')
