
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
ov=np.zeros_like(j)
mask=(j[...,3]>0)&(xx<384)&(yy<190)
ov[mask]=j[mask]
L=dict(L); L['ljer']=Image.fromarray(j); L['lcol']=Image.fromarray(ov)
layers=[]
for n in list(ORDER_NEW)+['lcol']:
    layers.append((n, L[n] if n in L else P[n]))
im,c=A.rig.layers.composite(layers,bg=(242,242,242,255))
rest=np.array(im.convert('RGB'))
src=np.array(Image.open('collar_fix/_work/src_on_jerkin.png').convert('RGB'))
blend=(src.astype(np.int16)*0.5+rest.astype(np.int16)*0.5).astype(np.uint8)
box=(130,305,210,450)
y0,x0,y1,x1=box
parts=[src[y0:y1,x0:x1], rest[y0:y1,x0:x1], blend[y0:y1,x0:x1]]
gap=np.full((y1-y0,3,3),20,np.uint8)
row=parts[0]
for p in parts[1:]:
    row=np.concatenate([row,gap,p],1)
Image.fromarray(row).resize((row.shape[1]*4,row.shape[0]*4), Image.NEAREST).save('collar_pants_fix/_work/view/restblend.png')
Image.fromarray(rest).save('collar_pants_fix/_work/view/rest_full.png')
