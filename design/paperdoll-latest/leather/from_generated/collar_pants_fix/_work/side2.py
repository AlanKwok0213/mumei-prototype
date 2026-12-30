
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
a=Image.fromarray(src[135:200,310:390]).resize((480,390), Image.LANCZOS)
a.save(base+'collar_pants_fix/_work/view/side_src2.png')
