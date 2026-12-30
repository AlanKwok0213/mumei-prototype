
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
v5=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_collar_v5.png').convert('RGBA'))
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))

def comp(arr):
    bg=np.full(arr.shape[:2]+(3,), 235, np.uint8)
    a=arr[...,3:4]/255.0
    return (arr[...,:3]*a + bg*(1-a)).astype(np.uint8)

def save_pair(arr, box, path, scale=14):
    x0,y0,x1,y1=box
    c=comp(arr)[y0:y1,x0:x1]
    s=src[y0:y1,x0:x1]
    gap=np.full((y1-y0, 2, 3), 180, np.uint8)
    both=np.concatenate([s, gap, c], axis=1)
    Image.fromarray(both).resize((both.shape[1]*scale, both.shape[0]*scale), Image.NEAREST).save(path)

b=v5.copy()
for y,x in [(154,322),(154,323),(155,321)]:
    b[y,x]=0
save_pair(b, (314,140,352,166), base+'collar_pants_fix/_work/view/tryB_near.png')

# also show alpha map of b near
print('B near')
for y in range(146,158):
    s=''
    for x in range(318,342):
        s += '#' if b[y,x,3]>20 else '.'
    print(y, s)

# far left tip colors
print('far left')
for y in range(142,152):
    vals=[]
    for x in range(393,406):
        vals.append('%d:a%d/%d,%d,%d' % (x, v5[y,x,3], v5[y,x,0], v5[y,x,1], v5[y,x,2]))
    print(y, ' '.join(vals))
