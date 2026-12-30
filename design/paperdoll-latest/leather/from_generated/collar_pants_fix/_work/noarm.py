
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
j=np.array(Image.open('collar_pants_fix/_work/jerkin_hk.png').convert('RGBA'))
off=np.array(Image.open('parts/leather_jerkin_torso.png').convert('RGBA'))
def render(i, jer, drop):
    L2=dict(L); L2['ljer']=Image.fromarray(jer)
    body=dict(A.rig.posed(P,i))
    le=A.posed_leather(P,L2,i)
    layers=[]
    for n in ORDER_NEW:
        if drop and n in ('uaL','faL','lbrL','haL'):
            continue
        layers.append((n, le[n] if n in le else body[n]))
    im,c=A.rig.layers.composite(layers,bg=(242,242,242,255))
    return np.array(im.convert('RGB'))
a=render(0,j,True)
b=render(0,off,True)
c=render(0,j,False)
src=np.array(Image.open('collar_fix/_work/src_on_jerkin.png').convert('RGB'))
box=(110,300,330,490)
y0,x0,y1,x1=box
parts=[src[y0:y1,x0:x1], a[y0:y1,x0:x1], b[y0:y1,x0:x1], c[y0:y1,x0:x1]]
gap=np.full((y1-y0,4,3),30,np.uint8)
row=parts[0]
for p in parts[1:]:
    row=np.concatenate([row,gap,p],1)
Image.fromarray(row).resize((row.shape[1]*2,row.shape[0]*2), Image.NEAREST).save('collar_pants_fix/_work/view/noarm_cmp.png')
