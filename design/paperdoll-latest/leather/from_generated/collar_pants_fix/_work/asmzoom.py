
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
for i in (0,4,8,12):
    im=Image.open(base+f'collar_pants_fix/_work/v6f_{i:02d}.png').convert('RGB')
    im.crop((300,110,470,230)).resize((680,480), Image.NEAREST).save(base+f'collar_pants_fix/_work/view/v6cz_{i:02d}.png')
src=Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB')
src.crop((300,110,470,230)).resize((680,480), Image.NEAREST).save(base+'collar_pants_fix/_work/view/srccz.png')
print('ok')
