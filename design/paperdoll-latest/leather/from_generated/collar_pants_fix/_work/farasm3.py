
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
ims=[src]
for i in (0,4,8,12):
    ims.append(np.array(Image.open(base+f'collar_pants_fix/_work/v6f_{i:02d}.png').convert('RGB')))
crops=[im[125:185,380:450] for im in ims]
gap=np.full((60,3,3),80,np.uint8)
row=crops[0]
for c in crops[1:]:
    row=np.concatenate([row,gap,c],axis=1)
Image.fromarray(row).resize((row.shape[1]*4,row.shape[0]*4), Image.NEAREST).save(base+'collar_pants_fix/_work/view/farasm3.png')
