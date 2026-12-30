
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/collar_pants_fix/_work/view/'
for i in (0,4,8,12):
    im=Image.open(base+f'v6cz_{i:02d}.png')
    print(i, im.size)
    im.crop((0,60,380,430)).save(base+f'tipasm{i}b.png')
