
from PIL import Image, ImageDraw
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/collar_pants_fix/_work/'
# save larger knee regions by scanning? just crop known areas from full frames
for i in (0,4,8,12):
    im=Image.open(base+f'ord_new_{i:02d}.png').convert('RGB')
    im.crop((240,430,560,700)).resize((640,540), Image.NEAREST).save(base+f'view/nk_{i:02d}.png')
print('ok')
