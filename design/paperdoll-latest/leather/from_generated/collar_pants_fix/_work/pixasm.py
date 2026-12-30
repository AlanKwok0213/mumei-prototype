
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
im=np.array(Image.open(base+'collar_pants_fix/_work/v6f_00.png').convert('RGB'))
# find dark collar tip by scanning
# save nearest zoom of upper left collar
Image.fromarray(im[120:190,300:380]).resize((640,560), Image.NEAREST).save(base+'collar_pants_fix/_work/view/pixasm00.png')
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
Image.fromarray(src[135:190,310:380]).resize((560,440), Image.NEAREST).save(base+'collar_pants_fix/_work/view/pixsrc.png')
