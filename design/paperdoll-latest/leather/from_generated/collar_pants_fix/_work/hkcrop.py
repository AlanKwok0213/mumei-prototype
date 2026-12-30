
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
Image.fromarray(src[120:210,300:460]).resize((480,270), Image.NEAREST).save(base+'collar_pants_fix/_work/view/hk_src.png')
for i in (0,4,8,12):
    f=np.array(Image.open(base+f'collar_pants_fix/_work/hkf_{i:02d}.png').convert('RGB'))
    Image.fromarray(f).resize((384,384), Image.LANCZOS).save(base+f'collar_pants_fix/_work/view/hk_full_{i:02d}.png')
