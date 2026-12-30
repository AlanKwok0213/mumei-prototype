
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
for i in (0,4,8,12):
    f=np.array(Image.open(base+f'collar_pants_fix/_work/v6f_{i:02d}.png').convert('RGB'))
    Image.fromarray(f[140:230,390:500]).resize((330,270), Image.NEAREST).save(base+f'collar_pants_fix/_work/view/fa_{i:02d}.png')
