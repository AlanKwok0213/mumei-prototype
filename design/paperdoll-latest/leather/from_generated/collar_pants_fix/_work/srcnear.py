
from PIL import Image
import numpy as np
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
Image.fromarray(src[120:200,300:420]).resize((600,400), Image.NEAREST).save(base+'collar_pants_fix/_work/view/srcnear.png')
jpg=Image.open(base+'_work/source.jpg')
print(jpg.size)
jpg.crop((380,140,560,250)).resize((720,440), Image.NEAREST).save(base+'collar_pants_fix/_work/view/srcjpg_near.png')
