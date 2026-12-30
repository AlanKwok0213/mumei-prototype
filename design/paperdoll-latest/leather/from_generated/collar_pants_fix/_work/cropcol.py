
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
src=Image.open(base+'_work/source.jpg').convert('RGB')
src.crop((300,20,760,280)).resize((690,390), Image.NEAREST).save(base+'collar_pants_fix/_work/view/src_collar_big.png')
for i in (0,4,8,12):
    im=Image.open(base+f'collar_pants_fix/_work/v6f_{i:02d}.png').convert('RGB')
    im.crop((280,20,540,230)).resize((520,420), Image.NEAREST).save(base+f'collar_pants_fix/_work/view/v6asm_{i:02d}.png')
print('ok')
