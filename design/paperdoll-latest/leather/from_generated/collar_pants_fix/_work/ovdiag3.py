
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
L=dict(L)
L['ljer']=Image.fromarray(j)
def get(n):
    im=L[n] if n in L else P[n]
    return np.array(im.convert('RGBA'))
for n in ['uaL','faL','lbrL','haL','uaR','torso','ljer']:
    a=get(n)
    ys,xs=np.where(a[...,3]>20)
    print(n, 'opaque', len(xs), 'bbox', xs.min(), ys.min(), xs.max(), ys.max())
arm=np.zeros((768,768),bool)
for n in ['uaL','faL','lbrL','haL']:
    arm |= get(n)[...,3]>20
jer=j[...,3]>20
ovl=jer & arm
print('jerkin covered by near arm', int(ovl.sum()))
if ovl.any():
    ys,xs=np.where(ovl)
    print('overlap bbox', xs.min(), ys.min(), xs.max(), ys.max())

def rest(drop=False, extra=None):
    layers=[]
    for n in ORDER_NEW:
        if drop and n in ('uaL','faL','lbrL','haL'):
            continue
        layers.append((n, L[n] if n in L else P[n]))
    if extra is not None:
        layers.append(('x', extra))
    im,c=A.rig.layers.composite(layers,bg=(242,242,242,255))
    return np.array(im.convert('RGB'))
full=rest(False)
noarm=rest(True)
yy,xx=np.mgrid[0:768,0:768]
ov=np.zeros_like(j)
m=(j[...,3]>0)&(xx<400)&(yy<280)
ov[m]=j[m]
big=rest(False, Image.fromarray(ov))
print('full vs noarm', int(np.any(full!=noarm,axis=2).sum()))
d=np.any(full!=noarm,axis=2)
if d.any():
    ys,xs=np.where(d)
    print('diff bbox', xs.min(), ys.min(), xs.max(), ys.max())
# top region diff
top=d & (yy<230)
print('top diff', int(top.sum()))
if top.any():
    ys,xs=np.where(top)
    print('top diff bbox', xs.min(), ys.min(), xs.max(), ys.max())
src=np.array(Image.open('collar_fix/_work/src_on_jerkin.png').convert('RGB'))
box=(120,300,280,460)
y0,x0,y1,x1=box
parts=[src[y0:y1,x0:x1], full[y0:y1,x0:x1], noarm[y0:y1,x0:x1], big[y0:y1,x0:x1]]
gap=np.full((y1-y0,4,3),30,np.uint8)
row=parts[0]
for p in parts[1:]:
    row=np.concatenate([row,gap,p],1)
Image.fromarray(row).resize((row.shape[1]*3,row.shape[0]*3), Image.NEAREST).save('collar_pants_fix/_work/view/ovdiag3.png')
vis=full.copy()
vis[ovl]=[255,0,0]
Image.fromarray(vis[120:280,300:460]).resize((480,480), Image.NEAREST).save('collar_pants_fix/_work/view/ovdiag3_ovl.png')
