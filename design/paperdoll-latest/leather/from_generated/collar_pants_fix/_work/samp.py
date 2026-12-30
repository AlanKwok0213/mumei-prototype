
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
rest=np.array(Image.open(base+'collar_pants_fix/_work/view/rest_hk_ov.png').convert('RGB'))
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
hk=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_hk.png').convert('RGBA'))
lines=[]
for y in [190,200,210,220,230,240,250,260,270,280,290,300]:
    lines.append(f'Y {y}')
    for x in range(318,350):
        lines.append(f'  x{x} rest {tuple(int(v) for v in rest[y,x])} src {tuple(int(v) for v in src[y,x])} ja {int(hk[y,x,3])} jrgb {tuple(int(v) for v in hk[y,x,:3])}')
open(base+'collar_pants_fix/_work/view/samp.txt','w').write('\n'.join(lines))
