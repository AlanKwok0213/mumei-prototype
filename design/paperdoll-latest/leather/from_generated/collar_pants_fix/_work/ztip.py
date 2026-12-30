
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
for i in (0,4,8,12):
    im=Image.open(base+f'collar_pants_fix/_work/view/upper_{i:02d}.png')
    print(i, im.size)
    im.crop((20,40,180,180)).resize((480,420), Image.NEAREST).save(base+f'collar_pants_fix/_work/view/ztip_{i:02d}.png')
