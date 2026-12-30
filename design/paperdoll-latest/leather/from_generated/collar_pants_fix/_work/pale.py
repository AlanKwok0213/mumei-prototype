
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
v5=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_collar_v5.png').convert('RGBA'))
rgb=v5[...,:3].astype(int)
lum=rgb.mean(2)
pale=(v5[...,3]>20)&(lum>145)
print('pale total', int(pale.sum()))
ys,xs=np.where(pale & (np.arange(768)[:,None]<210))
print('pale collar y<210', len(xs))
for y in range(135,205):
    row=np.where(pale[y])[0]
    if len(row):
        print(y, row.tolist(), [tuple(int(v) for v in rgb[y,x]) for x in row])

# source collar region comparison image: mark v5 edge
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
