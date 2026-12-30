
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
hk=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_hk.png').convert('RGBA'))
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
rest=np.array(Image.open(base+'collar_pants_fix/_work/view/rest_hk_ov.png').convert('RGB'))
# overlay jerkin edge on source
vis=src.copy()
op=hk[...,3]>40
edge=op & ~np.pad(op[1:,:], ((0,1),(0,0)), constant_values=False)
# boundary
from scipy import ndimage
er=ndimage.binary_erosion(op)
bd=op & ~er
vis[bd]=[255,0,0]
Image.fromarray(vis[132:190,380:448]).resize((408,348), Image.NEAREST).save(base+'collar_pants_fix/_work/view/faredge.png')
vis2=src.copy(); vis2[bd]=[0,255,0]
Image.fromarray(vis2[136:180,316:385]).resize((414,264), Image.NEAREST).save(base+'collar_pants_fix/_work/view/nearedge.png')
# rest far
vis3=rest.copy(); vis3[bd]=[255,0,0]
Image.fromarray(vis3[132:190,380:448]).resize((408,348), Image.NEAREST).save(base+'collar_pants_fix/_work/view/faredge_rest.png')
