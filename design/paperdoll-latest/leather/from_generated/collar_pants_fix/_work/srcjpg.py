
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
im=Image.open(base+'_work/source.jpg').convert('RGB')
print(im.size)
im.crop((250,80,780,420)).save(base+'collar_pants_fix/_work/view/source_collar.jpg')
