
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB')).astype(np.int16)
hk=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_hk.png').convert('RGBA'))
a=hk[...,3]>200
best=[]
for dy in range(-4,5):
    for dx in range(-4,5):
        s=np.roll(np.roll(src, dy, 0), dx, 1)
        diff=np.abs(hk[...,:3].astype(np.int16)-s).sum(2)
        best.append((int((a&(diff>60)).sum()), dx, dy, float(diff[a].mean())))
best.sort()
print(best[:8])
# show red map for current
diff=np.abs(hk[...,:3].astype(np.int16)-src).sum(2)
vis=hk[...,:3].copy()
vis[a & (diff>80)]=[255,0,0]
vis[hk[...,3]<=200]=[235,235,235]
Image.fromarray(vis[130:325,315:450]).resize((405,585), Image.NEAREST).save(base+'collar_pants_fix/_work/view/rediff.png')
