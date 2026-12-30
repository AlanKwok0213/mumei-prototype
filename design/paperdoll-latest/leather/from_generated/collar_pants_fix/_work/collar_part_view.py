
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
for name,fn in [
 ('v5','collar_pants_fix/_work/jerkin_collar_v5.png'),
 ('trial','collar_fix/parts/leather_jerkin_torso_collar.png'),
 ('orig','parts/leather_jerkin_torso.png'),
 ('src','collar_fix/_work/src_on_jerkin.png'),
]:
    im=Image.open(base+fn).convert('RGBA')
    bg=Image.new('RGBA', im.size, (235,235,235,255))
    bg.alpha_composite(im)
    bg.convert('RGB').crop((310,120,460,220)).resize((600,400), Image.NEAREST).save(base+f'collar_pants_fix/_work/view/cp_{name}.png')
    a=np.array(im)
    ys,xs=np.where(a[...,3]>20)
    print(name, im.size, xs.min(), xs.max(), ys.min(), ys.max())
