
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
shifts={0:(27,0),4:(31,-10),8:(27,0),12:(24,-12)}
crops=[]
for i,(dx,dy) in shifts.items():
    im=np.array(Image.open(base+f'collar_pants_fix/_work/hkf_{i:02d}.png').convert('RGB'))
    # posed = rest shifted by dx,dy. bring back by -dx,-dy
    im=np.roll(np.roll(im, -dy, 0), -dx, 1)
    crops.append(im)
box=(120,300,330,460)
y0,x0,y1,x1=box
parts=[src[y0:y1,x0:x1]]+[c[y0:y1,x0:x1] for c in crops]
gap=np.full((y1-y0,4,3),30,np.uint8)
row=parts[0]
for p in parts[1:]:
    row=np.concatenate([row,gap,p],1)
Image.fromarray(row).resize((row.shape[1]*2,row.shape[0]*2), Image.NEAREST).save(base+'collar_pants_fix/_work/view/aligned_tops.png')
