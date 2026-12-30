
from PIL import Image
import numpy as np
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
im=Image.open(base+'collar_pants_fix/_work/v6cz_00.png')
print(im.size)
im.crop((0,80,360,420)).save(base+'collar_pants_fix/_work/view/tipasm0b.png')
im4=Image.open(base+'collar_pants_fix/_work/v6cz_04.png')
im4.crop((0,80,360,420)).save(base+'collar_pants_fix/_work/view/tipasm4b.png')
