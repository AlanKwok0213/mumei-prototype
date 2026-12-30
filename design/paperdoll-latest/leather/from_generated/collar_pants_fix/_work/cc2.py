
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
for i in (0,4,8,12):
    im=Image.open(base+f'collar_pants_fix/_work/curvef_{i:02d}.png').convert('RGB')
    im.crop((310,120,430,210)).resize((480,360), Image.LANCZOS).save(base+f'collar_pants_fix/_work/view/cc2_{i:02d}.png')
