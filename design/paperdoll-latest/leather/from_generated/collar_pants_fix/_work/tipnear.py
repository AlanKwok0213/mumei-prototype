
from PIL import Image
import numpy as np
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
im=np.array(Image.open(base+'collar_pants_fix/_work/v6f_00.png').convert('RGB'))
# find dark pixels in upper area
dark=(im.mean(2)<80)
ys,xs=np.where(dark[100:220,280:460])
print(ys.min()+100, xs.min()+280, ys.max()+100, xs.max()+280)
Image.fromarray(im[130:200,320:410]).resize((540,420), Image.NEAREST).save(base+'collar_pants_fix/_work/view/tipnear00.png')
im4=np.array(Image.open(base+'collar_pants_fix/_work/v6f_04.png').convert('RGB'))
Image.fromarray(im4[120:200,320:420]).resize((500,400), Image.NEAREST).save(base+'collar_pants_fix/_work/view/tipnear04.png')
