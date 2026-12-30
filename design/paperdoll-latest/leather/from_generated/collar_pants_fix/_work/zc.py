
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
for i in (0,4,8,12):
    im=Image.open(base+f'collar_pants_fix/_work/v6f_{i:02d}.png').convert('RGB')
    im.crop((300,90,470,230)).resize((510,420), Image.LANCZOS).save(base+f'collar_pants_fix/_work/view/zc_{i:02d}.png')
