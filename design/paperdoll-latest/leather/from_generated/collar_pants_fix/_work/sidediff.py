
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
rest=np.array(Image.open(base+'collar_pants_fix/_work/view/rest_full.png').convert('RGB'))
j=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_hk.png').convert('RGBA'))
m=np.load(base+'collar_pants_fix/_work/leather_mask.npy')
d=np.abs(src.astype(int)-rest.astype(int)).sum(2)
vis=rest.copy()
vis[d>70]=(vis[d>70]*0.4+np.array([255,0,0])*0.6).astype(np.uint8)
# green where source leather but rest not leather-like? 
box=(125,300,330,465)
y0,x0,y1,x1=box
Image.fromarray(vis[y0:y1,x0:x1]).resize(((x1-x0)*3,(y1-y0)*3), Image.NEAREST).save(base+'collar_pants_fix/_work/view/sidediff.png')
