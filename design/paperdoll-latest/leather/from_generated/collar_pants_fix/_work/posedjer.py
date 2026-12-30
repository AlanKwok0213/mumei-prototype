
import os, sys
os.chdir('/workspace/paperdoll_1228/leather_parts_1230/from_generated')
sys.path.insert(0,'_work')
import assemble as A
import numpy as np
from PIL import Image
P,L=A.load()
j=np.array(Image.open('collar_pants_fix/_work/jerkin_hk.png').convert('RGBA'))
L=dict(L); L['ljer']=Image.fromarray(j)
le=A.posed_leather(P,L,0)
pj=np.array(le['ljer'].convert('RGBA'))
def comp(im):
    bg=np.full(im.shape[:2]+(3,),235,np.uint8)
    al=im[...,3:4].astype(np.float32)/255
    return (im[...,:3].astype(np.float32)*al+bg*(1-al)).astype(np.uint8)
rest=comp(j)
posed=comp(pj)
src=np.array(Image.open('collar_fix/_work/src_on_jerkin.png').convert('RGB'))
box=(120,300,250,460)
y0,x0,y1,x1=box
parts=[src[y0:y1,x0:x1], rest[y0:y1,x0:x1], posed[y0:y1,x0:x1]]
gap=np.full((y1-y0,4,3),40,np.uint8)
row=parts[0]
for p in parts[1:]:
    row=np.concatenate([row,gap,p],1)
Image.fromarray(row).resize((row.shape[1]*3,row.shape[0]*3), Image.NEAREST).save('collar_pants_fix/_work/view/posed_vs_rest.png')
# alpha stats near collar outer
sub=j[135:175, 320:350, 3]
print('outer alpha max', sub.max(), 'mean nonzero', sub[sub>0].mean() if np.any(sub>0) else 0)
print('posed bbox', end=' ')
ys,xs=np.where(pj[...,3]>20)
print(xs.min(), xs.max(), ys.min(), ys.max())
