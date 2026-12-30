
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB')).astype(int)
rest=np.array(Image.open(base+'collar_pants_fix/_work/view/rest_hk_ov.png').convert('RGB')).astype(int)
hk=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_hk.png').convert('RGBA'))
yy,xx=np.mgrid[0:768,0:768]
bg=np.array([242,242,242])
srcbg=np.abs(src-np.array([244,244,244])).sum(2)<18
rest_not_bg=np.abs(rest-bg).sum(2)>25
spill=srcbg & rest_not_bg & (hk[...,3]<20) & (yy>130) & (yy<325) & (xx>300) & (xx<470)
print('spill', int(spill.sum()))
ys,xs=np.where(spill)
if len(xs):
    print('bbox', xs.min(), ys.min(), xs.max(), ys.max())
vis=rest.astype(np.uint8).copy()
vis[spill]=[255,0,0]
Image.fromarray(vis[125:330,300:470]).resize((510,615), Image.NEAREST).save(base+'collar_pants_fix/_work/view/spill.png')
# also source not bg where rest is bg inside jerkin region? 
