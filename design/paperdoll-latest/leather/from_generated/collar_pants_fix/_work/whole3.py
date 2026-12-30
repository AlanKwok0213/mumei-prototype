
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
frames=[]
for i in (0,4,8,12):
    frames.append(np.array(Image.open(base+f'collar_pants_fix/_work/hkf_{i:02d}.png').convert('RGB')))
# torso region roughly
box=(110,300,300,470)
y0,x0,y1,x1=box
crops=[src[y0:y1,x0:x1]]+[f[y0:y1,x0:x1] for f in frames]
gap=np.full((y1-y0,6,3),40,np.uint8)
row=crops[0]
for p in crops[1:]:
    row=np.concatenate([row,gap,p],axis=1)
Image.fromarray(row).resize((row.shape[1]*2,row.shape[0]*2), Image.NEAREST).save(base+'collar_pants_fix/_work/view/whole_asm.png')
# also check if torso pose differs: save larger context
