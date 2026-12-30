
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
L=dict(L)
L['ljer']=Image.fromarray(j)

def make_ov(mask):
    ov=np.zeros_like(j)
    ov[mask]=j[mask]
    return Image.fromarray(ov)

variants={
 'cur': (j[...,3]>0)&(xx<384)&(yy<190),
 'y210': (j[...,3]>0)&(xx<384)&(yy<210),
 'y230': (j[...,3]>0)&(xx<384)&(yy<230),
 'noarm': None,
}

def render(i, ovimg, drop_near=False):
    body=dict(A.rig.posed(P,i))
    le=A.posed_leather(P,L,i)
    layers=[]
    names=list(ORDER_NEW)
    if drop_near:
        names=[n for n in names if n not in ('uaL','faL','lbrL','haL')]
    for n in names:
        layers.append((n, le[n] if n in le else body[n]))
    if ovimg is not None and not drop_near:
        Q=dict(P); Q['torso']=ovimg
        col=dict(A.rig.posed(Q,i))['torso']
        layers.append(('lcol', col))
    im,c=A.rig.layers.composite(layers,bg=(242,242,242,255))
    return np.array(im.convert('RGB'))

crops=[]
labels=[]
for name,mask in variants.items():
    ov=None if mask is None else make_ov(mask)
    im=render(0, ov, drop_near=(name=='noarm'))
    crops.append(im[115:300, 300:470])
src=np.array(Image.open('collar_fix/_work/src_on_jerkin.png').convert('RGB'))
crops.insert(0, src[115:300, 300:470])
h=crops[0].shape[0]
gap=np.full((h,5,3),30,np.uint8)
row=crops[0]
for p in crops[1:]:
    row=np.concatenate([row,gap,p],axis=1)
Image.fromarray(row).resize((row.shape[1]*2,row.shape[0]*2), Image.NEAREST).save('collar_pants_fix/_work/view/ov_variants.png')
print('ok', [c.shape for c in crops])
