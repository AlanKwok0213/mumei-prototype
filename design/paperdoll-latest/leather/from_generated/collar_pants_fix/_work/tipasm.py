
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
im=Image.open(base+'collar_pants_fix/_work/v6f_00.png').convert('RGB')
im.crop((310,130,370,175)).resize((480,360), Image.NEAREST).save(base+'collar_pants_fix/_work/view/tipasm0.png')
im4=Image.open(base+'collar_pants_fix/_work/v6f_04.png').convert('RGB')
im4.crop((310,130,370,175)).resize((480,360), Image.NEAREST).save(base+'collar_pants_fix/_work/view/tipasm4.png')
src=Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB')
src.crop((310,130,370,175)).resize((480,360), Image.NEAREST).save(base+'collar_pants_fix/_work/view/tipsrc.png')
