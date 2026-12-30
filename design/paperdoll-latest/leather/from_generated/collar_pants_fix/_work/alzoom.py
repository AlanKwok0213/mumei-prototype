
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
f0=np.array(Image.open(base+'collar_pants_fix/_work/hkf_00.png').convert('RGB'))
# frame 0 dx=27 dy=0 means posed is shifted +27 in x relative to rest? 
# alignpose said best (score, 27, 0). Need to know direction.
# Try shifting frame by -27
shift=np.full_like(f0,242)
shift[:, :-27]=f0[:, 27:]
rest=np.array(Image.open(base+'collar_pants_fix/_work/view/rest_hk_ov.png').convert('RGB'))
def crop(im):
    return im[125:330,305:455]
parts=[crop(src), crop(rest), crop(shift), crop(f0)]
gap=np.full((parts[0].shape[0],3,3),0,np.uint8)
row=parts[0]
for p in parts[1:]:
    row=np.concatenate([row,gap,p],1)
Image.fromarray(row).resize((row.shape[1]*2,row.shape[0]*2), Image.NEAREST).save(base+'collar_pants_fix/_work/view/alzoom.png')
# also opposite shift
shift2=np.full_like(f0,242)
shift2[:, 27:]=f0[:, :-27]
parts=[crop(src), crop(shift2)]
row=np.concatenate([parts[0], gap, parts[1]],1)
Image.fromarray(row).resize((row.shape[1]*2,row.shape[0]*2), Image.NEAREST).save(base+'collar_pants_fix/_work/view/alzoom2.png')
