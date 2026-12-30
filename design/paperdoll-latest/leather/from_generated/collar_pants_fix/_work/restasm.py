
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
yy,xx=np.mgrid[0:768,0:768]
def ov_from(mask):
    ov=np.zeros_like(j); ov[mask]=j[mask]; return Image.fromarray(ov)
L=dict(L)
L['ljer']=Image.fromarray(j)
L['lcol']=ov_from((j[...,3]>0)&(xx<384)&(yy<190))
L['lcol2']=ov_from((j[...,3]>0)&(xx<370)&(yy<230))

def rest(extra=None, drop_near=False):
    layers=[]
    for n in ORDER_NEW:
        if drop_near and n in ('uaL','faL','lbrL','haL'):
            continue
        layers.append((n, L[n] if n in L else P[n]))
    if extra:
        layers.append((extra, L[extra]))
    im,c=A.rig.layers.composite(layers,bg=(242,242,242,255))
    return np.array(im.convert('RGB'))
src=np.array(Image.open('collar_fix/_work/src_on_jerkin.png').convert('RGB'))
ims=[src, rest('lcol'), rest('lcol2'), rest(None, True), rest(None)]
box=(120,300,330,460)
y0,x0,y1,x1=box
parts=[im[y0:y1,x0:x1] for im in ims]
gap=np.full((y1-y0,4,3),30,np.uint8)
row=parts[0]
for p in parts[1:]:
    row=np.concatenate([row,gap,p],1)
Image.fromarray(row).resize((row.shape[1]*2,row.shape[0]*2), Image.NEAREST).save('collar_pants_fix/_work/view/rest_tops.png')
print('saved')
