
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
f0=np.array(Image.open(base+'collar_pants_fix/_work/hkf_00.png').convert('RGB'))
shift=np.full_like(f0,242)
shift[:, :-27]=f0[:, 27:]
rest=np.array(Image.open(base+'collar_pants_fix/_work/view/rest_hk_ov.png').convert('RGB'))
for name,b in [('far',(130,380,190,450)),('near',(135,315,185,385)),('body',(160,315,320,450))]:
    y0,x0,y1,x1=b
    parts=[src[y0:y1,x0:x1], rest[y0:y1,x0:x1], shift[y0:y1,x0:x1]]
    gap=np.full((y1-y0,3,3),0,np.uint8)
    row=parts[0]
    for p in parts[1:]:
        row=np.concatenate([row,gap,p],1)
    Image.fromarray(row).resize((row.shape[1]*4,row.shape[0]*4), Image.NEAREST).save(base+f'collar_pants_fix/_work/view/alz_{name}.png')
