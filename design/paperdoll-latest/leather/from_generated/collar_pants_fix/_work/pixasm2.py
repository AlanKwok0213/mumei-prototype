
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
im=np.array(Image.open(base+'collar_pants_fix/_work/v6f_00.png').convert('RGB'))
Image.fromarray(im[140:220,330:430]).resize((500,400), Image.NEAREST).save(base+'collar_pants_fix/_work/view/pixasm00b.png')
im4=np.array(Image.open(base+'collar_pants_fix/_work/v6f_04.png').convert('RGB'))
Image.fromarray(im4[120:210,320:430]).resize((550,450), Image.NEAREST).save(base+'collar_pants_fix/_work/view/pixasm04b.png')
