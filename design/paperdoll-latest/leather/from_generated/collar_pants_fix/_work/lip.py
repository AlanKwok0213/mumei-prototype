
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB')).astype(int)
v5=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_collar_v5.png').convert('RGBA'))
print('source near lip')
for y in range(148,164):
    vals=[]
    for x in range(320,342):
        vals.append('%d:%d,%d,%d%s' % (x, src[y,x,0], src[y,x,1], src[y,x,2], '*' if v5[y,x,3]>20 else ''))
    print(y, ' '.join(vals))
