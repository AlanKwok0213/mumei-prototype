
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
m=np.load(base+'collar_pants_fix/_work/leather_mask.npy')
hk=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_hk.png').convert('RGBA'))
out=np.full_like(src, 235)
out[m]=src[m]
def comp(im):
    bg=np.full(im.shape[:2]+(3,),235,np.uint8)
    al=im[...,3:4].astype(np.float32)/255
    return (im[...,:3].astype(np.float32)*al+bg*(1-al)).astype(np.uint8)
box=(136,385,190,455)
y0,x0,y1,x1=box
gap=np.full((y1-y0,2,3),0,np.uint8)
row=np.concatenate([src[y0:y1,x0:x1],gap,out[y0:y1,x0:x1],gap,comp(hk)[y0:y1,x0:x1]],1)
Image.fromarray(row).resize((row.shape[1]*6,row.shape[0]*6), Image.NEAREST).save(base+'collar_pants_fix/_work/view/maskcmp_far.png')
# difference map whole jerkin
jm=hk[...,3]>20
vis=np.full_like(src, 235)
vis[m]=[80,140,200]
vis[jm]=[160,100,60]
vis[m & jm]=[90,70,50]
vis[m & ~jm]=[0,220,0]
vis[jm & ~m]=[255,0,0]
Image.fromarray(vis[125:330,295:470]).resize((350,410), Image.NEAREST).save(base+'collar_pants_fix/_work/view/mask_vs_j.png')
yy,xx=np.mgrid[0:768,0:768]
near=(yy>=140)&(yy<=170)&(xx>=315)&(xx<=345)
print('near mask not j', int((m&near&~jm).sum()), 'j not mask', int((jm&near&~m).sum()))
