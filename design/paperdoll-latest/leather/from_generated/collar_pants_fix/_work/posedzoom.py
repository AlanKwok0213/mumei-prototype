
import os, sys
os.chdir('/workspace/paperdoll_1228/leather_parts_1230/from_generated')
sys.path.insert(0,'_work')
import assemble as A
import numpy as np
from PIL import Image
P,L=A.load()
j=np.array(Image.open('collar_pants_fix/_work/jerkin_hk.png').convert('RGBA'))
L=dict(L); L['ljer']=Image.fromarray(j)
def comp(im):
    im=np.array(im.convert('RGBA'))
    bg=np.full(im.shape[:2]+(3,),235,np.uint8)
    al=im[...,3:4].astype(np.float32)/255
    return (im[...,:3].astype(np.float32)*al+bg*(1-al)).astype(np.uint8)
crops=[]
for i in (0,4,8,12):
    le=A.posed_leather(P,L,i)
    arr=comp(le['ljer'])
    ys,xs=np.where(np.array(le['ljer'].convert('RGBA'))[...,3]>20)
    print(i, xs.min(), xs.max(), ys.min(), ys.max())
    crops.append(arr[ys.min()-8:ys.min()+120, xs.min()-8:xs.max()+8])
# pad to same height
H=max(c.shape[0] for c in crops)
W=max(c.shape[1] for c in crops)
pads=[]
for c in crops:
    p=np.full((H,W,3),235,np.uint8)
    p[:c.shape[0],:c.shape[1]]=c
    pads.append(p)
gap=np.full((H,4,3),30,np.uint8)
row=pads[0]
for p in pads[1:]:
    row=np.concatenate([row,gap,p],1)
Image.fromarray(row).resize((row.shape[1]*2,row.shape[0]*2), Image.NEAREST).save('collar_pants_fix/_work/view/posed_jerkins.png')
