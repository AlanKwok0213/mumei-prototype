
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB')).astype(int)
for y in range(152,160):
    row=[]
    for x in range(314,326):
        row.append(f'{x}:{tuple(src[y,x].tolist())}')
    print(y, ' '.join(row))
