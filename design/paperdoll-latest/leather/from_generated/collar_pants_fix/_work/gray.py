
import os, sys
os.chdir('/workspace/paperdoll_1228/leather_parts_1230/from_generated')
sys.path.insert(0,'_work')
import assemble as A
import numpy as np
from PIL import Image
P,L=A.load()
torso=np.array(P['torso'].convert('RGBA'))
j=np.array(Image.open('collar_pants_fix/_work/jerkin_hk.png').convert('RGBA'))
rest=np.array(Image.open('collar_pants_fix/_work/view/rest_full.png').convert('RGB'))
# gray pixels on rest near left side of jerkin
# sample
lines=[]
for y in range(180, 310, 4):
    row=[]
    for x in range(318, 345):
        r,g,b=rest[y,x]
        ja=j[y,x,3]
        ta=torso[y,x,3]
        row.append(f'{x}:{r},{g},{b}/j{ja}/t{ta}')
    lines.append(f'y{y} '+' '.join(row))
open('collar_pants_fix/_work/view/gray.txt','w').write('\n'.join(lines))
# visualize torso outline vs jerkin
def comp(im):
    bg=np.full(im.shape[:2]+(3,),235,np.uint8)
    al=im[...,3:4].astype(np.float32)/255
    return (im[...,:3].astype(np.float32)*al+bg*(1-al)).astype(np.uint8)
vis=comp(torso)
a=j[...,3]>40
e=np.zeros_like(a)
e[1:] |= a[1:]&~a[:-1]; e[:-1] |= a[:-1]&~a[1:]
e[:,1:] |= a[:,1:]&~a[:,:-1]; e[:,:-1] |= a[:,:-1]&~a[:,1:]
vis[e]=[255,0,0]
Image.fromarray(vis[130:330,300:460]).resize((320,400), Image.NEAREST).save('collar_pants_fix/_work/view/torso_vs_jer.png')
