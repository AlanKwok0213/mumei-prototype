
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB')).astype(int)
v6=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_collar_v6try.png').convert('RGBA'))
mask=np.load(base+'collar_pants_fix/_work/leather_mask.npy')
out=np.full(src.shape, 235, np.uint8)
# source leather green
out[mask]=(40,140,60)
# v6 alpha red overlay where not mask
va=v6[...,3]>0
both=va & mask
onlyv=va & ~mask
out[both]=(40,90,140)
out[onlyv]=(200,40,40)
Image.fromarray(out[130:210,310:450]).resize((560,320), Image.NEAREST).save(base+'collar_pants_fix/_work/view/silcmp.png')
# print left edge of mask and v6
lines=[]
for y in range(138,190):
    xs=np.where(mask[y,300:420])[0]+300
    xv=np.where(va[y,300:420])[0]+300
    lines.append(f'y{y} maskL={xs.min() if len(xs) else "-"} maskR={xs.max() if len(xs) else "-"} v6L={xv.min() if len(xv) else "-"} v6R={xv.max() if len(xv) else "-"}')
open(base+'collar_pants_fix/_work/view/silcmp.txt','w').write('\n'.join(lines))
