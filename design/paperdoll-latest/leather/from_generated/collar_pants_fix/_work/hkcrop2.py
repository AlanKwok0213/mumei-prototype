
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
for i in (0,4,8,12):
    f=np.array(Image.open(base+f'collar_pants_fix/_work/hkf_{i:02d}.png').convert('RGB'))
    # find collar by dark pixels upper
    Image.fromarray(f[120:220,300:470]).resize((510,300), Image.NEAREST).save(base+f'collar_pants_fix/_work/view/hkc_{i:02d}.png')
