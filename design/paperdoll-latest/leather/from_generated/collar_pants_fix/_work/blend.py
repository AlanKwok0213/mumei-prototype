
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
im=np.array(Image.open(base+'collar_pants_fix/_work/hkf_00.png').convert('RGB'))
im=np.roll(im, -27, 1)
blend=(src.astype(np.int16)*0.5+im.astype(np.int16)*0.5).astype(np.uint8)
box=(125,305,220,455)
y0,x0,y1,x1=box
parts=[src[y0:y1,x0:x1], im[y0:y1,x0:x1], blend[y0:y1,x0:x1]]
gap=np.full((y1-y0,3,3),20,np.uint8)
row=parts[0]
for p in parts[1:]:
    row=np.concatenate([row,gap,p],1)
Image.fromarray(row).resize((row.shape[1]*4,row.shape[0]*4), Image.NEAREST).save(base+'collar_pants_fix/_work/view/blend_collar.png')
# difference magnitude
d=np.abs(src.astype(int)-im.astype(int)).sum(2)
vis=src.copy()
vis[d>80]=[255,0,0]
Image.fromarray(vis[y0:y1,x0:x1]).resize(((x1-x0)*4,(y1-y0)*4), Image.NEAREST).save(base+'collar_pants_fix/_work/view/blend_diff.png')
