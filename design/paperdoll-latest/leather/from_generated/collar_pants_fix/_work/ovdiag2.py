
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
def ov_from(mask):
    ov=np.zeros_like(j); ov[mask]=j[mask]; return Image.fromarray(ov)
L['lcol']=ov_from((j[...,3]>0)&(xx<384)&(yy<190))
L['lcolbig']=ov_from((j[...,3]>0)&(xx<400)&(yy<280))

def rest(extra=None):
    layers=[]
    for n in ORDER_NEW:
        layers.append((n, L[n] if n in L else P[n]))
    if extra:
        layers.append((extra, L[extra]))
    im,c=A.rig.layers.composite(layers,bg=(242,242,242,255))
    return np.array(im.convert('RGB'))
src=np.array(Image.open('collar_fix/_work/src_on_jerkin.png').convert('RGB'))
a=rest(None); b=rest('lcol'); c=rest('lcolbig')
print('none vs col', int(np.any(a!=b,axis=2).sum()))
print('none vs big', int(np.any(a!=c,axis=2).sum()))
print('col vs big', int(np.any(b!=c,axis=2).sum()))
ov=np.array(L['lcolbig'])
print('big overlay opaque', int((ov[...,3]>0).sum()))
box=(120,300,330,460)
y0,x0,y1,x1=box
parts=[src[y0:y1,x0:x1], a[y0:y1,x0:x1], b[y0:y1,x0:x1], c[y0:y1,x0:x1]]
gap=np.full((y1-y0,4,3),30,np.uint8)
row=parts[0]
for p in parts[1:]:
    row=np.concatenate([row,gap,p],1)
Image.fromarray(row).resize((row.shape[1]*2,row.shape[0]*2), Image.NEAREST).save('collar_pants_fix/_work/view/ovdiag2.png')
