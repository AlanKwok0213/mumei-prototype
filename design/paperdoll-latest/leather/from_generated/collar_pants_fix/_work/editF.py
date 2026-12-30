
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
v6=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_collar_v6try.png').convert('RGBA'))

def comp(arr):
    bg=np.full(arr.shape[:2]+(3,), 235, np.uint8)
    a=arr[...,3:4].astype(np.float32)/255.0
    return (arr[...,:3].astype(np.float32)*a + bg*(1-a)).astype(np.uint8)

def save_pair(arr, box, path, scale=10):
    x0,y0,x1,y1=box
    cc=comp(arr)[y0:y1,x0:x1]
    s=src[y0:y1,x0:x1]
    gap=np.full((y1-y0, 2, 3), 180, np.uint8)
    both=np.concatenate([s, gap, cc], axis=1)
    Image.fromarray(both).resize((both.shape[1]*scale, both.shape[0]*scale), Image.NEAREST).save(path)

f=v6.copy()
# round near end: drop lower-left corner so end curves instead of flat stub
f[153,323]=0
# soften top-left of end
# far: darken pale underside of far collar left so it reads as folded leather
for y in range(146,158):
    for x in range(394,408):
        if f[y,x,3]>20 and f[y,x,:3].astype(int).mean()>145:
            # blend toward nearby leather
            f[y,x,0]=min(int(f[y,x,0]), 110)
            f[y,x,1]=min(int(f[y,x,1]), 82)
            f[y,x,2]=min(int(f[y,x,2]), 64)
# round far top-left point: trim the single peak pixel if it sticks
# inspect peak
print('peak', f[143,395:399].tolist())

save_pair(f, (314,140,360,168), base+'collar_pants_fix/_work/view/tryF_near.png')
save_pair(f, (388,138,444,176), base+'collar_pants_fix/_work/view/tryF_far.png')
Image.fromarray(f).save(base+'collar_pants_fix/_work/jerkin_collar_v8try.png')
