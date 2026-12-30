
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
h=np.array(Image.open('collar_pants_fix/_work/man_H.png').convert('RGBA'))
k=np.array(Image.open('collar_pants_fix/_work/far_K.png').convert('RGBA'))
j=h.copy()
# merge far K changes
diff=np.any(k!=np.array(Image.open('collar_pants_fix/_work/jerkin_collar_v6try.png').convert('RGBA')), axis=2)
j[diff]=k[diff]
yy,xx=np.mgrid[0:768,0:768]
ov=np.zeros_like(j)
mask=(j[...,3]>0)&(xx<384)&(yy<190)
ov[mask]=j[mask]
Image.fromarray(j).save('collar_pants_fix/_work/jerkin_hk.png')
Image.fromarray(ov).save('collar_pants_fix/_work/collar_over_hk.png')
L=dict(L)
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
    return im.convert('RGB')

for i in (0,4,8,12):
    render(i).save(f'collar_pants_fix/_work/hkf_{i:02d}.png')
