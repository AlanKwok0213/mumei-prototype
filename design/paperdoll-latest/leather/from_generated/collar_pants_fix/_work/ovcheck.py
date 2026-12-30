
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
j=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_hk.png').convert('RGBA'))
ov=np.array(Image.open(base+'collar_pants_fix/_work/collar_over_hk.png').convert('RGBA'))
yy,xx=np.mgrid[0:768,0:768]
# near collar region: left side of jerkin, upper
m=j[...,3]>0
# print rows of near collar left edge and right? 
lines=[]
for y in range(135, 230):
    xs=np.where(m[y, 300:400])[0]+300
    ox=np.where(ov[y,:,3]>0)[0]
    if len(xs):
        lines.append(f'y{y} jerkin x {xs.min()}-{xs.max()} n={len(xs)} ov {ox.min() if len(ox) else "-"}-{ox.max() if len(ox) else "-"} n={len(ox)}')
open(base+'collar_pants_fix/_work/view/ovcheck.txt','w').write('\n'.join(lines))
# visualize overlay in red on jerkin
def comp(im):
    bg=np.full(im.shape[:2]+(3,),235,np.uint8)
    al=im[...,3:4].astype(np.float32)/255
    return (im[...,:3].astype(np.float32)*al+bg*(1-al)).astype(np.uint8)
vis=comp(j)
vis[ov[...,3]>0] = (vis[ov[...,3]>0]*0.45 + np.array([220,30,30])*0.55).astype(np.uint8)
Image.fromarray(vis[120:250,300:460]).resize((320,260), Image.NEAREST).save(base+'collar_pants_fix/_work/view/ov_vis.png')
