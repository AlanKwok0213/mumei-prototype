
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
src=Image.open(base+'_work/source.jpg').convert('RGB')
src.crop((300,140,560,340)).resize((520,400), Image.LANCZOS).save(base+'collar_pants_fix/_work/view/pair_src.png')
im=Image.open(base+'collar_pants_fix/_work/v6f_04.png').convert('RGB')
im.crop((280,70,520,250)).resize((480,360), Image.LANCZOS).save(base+'collar_pants_fix/_work/view/pair_asm4.png')
