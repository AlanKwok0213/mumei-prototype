
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/collar_pants_fix/_work/view/'
for i in (0,4,8,12):
    im=Image.open(base+f'upper_{i:02d}.png')
    im.crop((140,40,310,190)).resize((510,450), Image.NEAREST).save(base+f'zfar_{i:02d}.png')
