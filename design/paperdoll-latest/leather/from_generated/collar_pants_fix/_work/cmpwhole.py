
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
L=dict(L)
src=np.array(Image.open('collar_fix/_work/src_on_jerkin.png').convert('RGB'))
yy,xx=np.mgrid[0:768,0:768]

def rest(path, overlay=True):
    j=np.array(Image.open(path).convert('RGBA'))
    L2=dict(L); L2['ljer']=Image.fromarray(j)
    ov=np.zeros_like(j)
    m=(j[...,3]>0)&(xx<384)&(yy<200)
    ov[m]=j[m]
    layers=[]
    for n in ORDER_NEW:
        layers.append((n, L2[n] if n in L2 else P[n]))
    if overlay:
        layers.append(('lcol', Image.fromarray(ov)))
    im,c=A.rig.layers.composite(layers,bg=(242,242,242,255))
    return np.array(im.convert('RGB'))

hk='collar_pants_fix/_work/jerkin_hk.png'
b='collar_pants_fix/_work/jerkin_whole_b.png'
off='parts/leather_jerkin_torso.png'
ims=[src, rest(off), rest(hk), rest(b)]
box=(120,300,330,460)
y0,x0,y1,x1=box
parts=[im[y0:y1,x0:x1] for im in ims]
gap=np.full((y1-y0,4,3),20,np.uint8)
row=parts[0]
for p in parts[1:]:
    row=np.concatenate([row,gap,p],1)
Image.fromarray(row).resize((row.shape[1]*2,row.shape[0]*2), Image.NEAREST).save('collar_pants_fix/_work/view/cmpwhole.png')
print('ok')
