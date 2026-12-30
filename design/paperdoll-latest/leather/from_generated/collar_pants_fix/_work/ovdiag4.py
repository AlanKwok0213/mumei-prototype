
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
L=dict(L); L['ljer']=Image.fromarray(j)
yy,xx=np.mgrid[0:768,0:768]
ov=np.zeros_like(j)
m=(j[...,3]>0)&(xx<400)&(yy<280)
ov[m]=j[m]
print('overlay alpha unique', np.unique(ov[...,3])[:20], 'count>0', int((ov[...,3]>0).sum()), 'count==255', int((ov[...,3]==255).sum()))

def rest(extra=None):
    layers=[]
    for n in ORDER_NEW:
        layers.append((n, L[n] if n in L else P[n]))
    if extra is not None:
        layers.append(('x', extra))
    im,c=A.rig.layers.composite(layers,bg=(242,242,242,255))
    return np.array(im.convert('RGB'))
full=rest(None)
big=rest(Image.fromarray(ov))
d=np.any(full!=big,axis=2)
ys,xs=np.where(d)
print('changed', int(d.sum()), 'bbox', xs.min(), ys.min(), xs.max(), ys.max())
# group by y bands
for y0 in range(130,280,10):
    c=int(d[y0:y0+10].sum())
    if c: print(' y', y0, c)
vis=full.copy(); vis[d]=[0,255,0]
Image.fromarray(vis[120:280,300:460]).resize((480,480), Image.NEAREST).save('collar_pants_fix/_work/view/ovdiag4.png')
# check composite signature
import inspect
print(inspect.signature(A.rig.layers.composite))
print(inspect.getsource(A.rig.layers.composite)[:1500])
