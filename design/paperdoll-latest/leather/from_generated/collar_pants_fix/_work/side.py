
from PIL import Image
import numpy as np
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
src=Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB')
# rest collar near end around x320-360 y140-175
src.crop((312,136,372,186)).resize((360,300), Image.NEAREST).save(base+'collar_pants_fix/_work/view/side_src.png')
for i in (0,4,8,12):
    im=Image.open(base+f'collar_pants_fix/_work/v6f_{i:02d}.png').convert('RGB')
    # save full upper body to locate
    im.crop((250,40,560,250)).save(base+f'collar_pants_fix/_work/view/upper_{i:02d}.png')
