
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
v5=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_collar_v5.png').convert('RGBA'))
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))

def comp(arr):
    bg=np.full(arr.shape[:2]+(3,), 235, np.uint8)
    a=arr[...,3:4]/255.0
    return (arr[...,:3]*a + bg*(1-a)).astype(np.uint8)

def save_pair(arr, box, path, scale=12):
    x0,y0,x1,y1=box
    c=comp(arr)[y0:y1,x0:x1]
    s=src[y0:y1,x0:x1]
    gap=np.full((y1-y0, 2, 3), 180, np.uint8)
    both=np.concatenate([s, gap, c], axis=1)
    Image.fromarray(both).resize((both.shape[1]*scale, both.shape[0]*scale), Image.NEAREST).save(path)

# candidate A: trim near point
a=v5.copy()
a[155,321]=0
a[154,322]=0
save_pair(a, (314,140,350,168), base+'collar_pants_fix/_work/view/tryA_near.png')

# candidate B: trim point and add rounded lower lip from source if leather-like
b=a.copy()
# inspect source around outer end lower
save_pair(v5, (314,140,350,168), base+'collar_pants_fix/_work/view/v5_vs_src_near.png')
save_pair(v5, (388,138,442,176), base+'collar_pants_fix/_work/view/v5_vs_src_far.png')

# candidate C far: remove pale outer protrusions
c=v5.copy()
for y,x in [(159,429),(159,430),(159,431),(160,430),(160,431),(160,432),(161,430),(161,431),(161,433),(157,428),(158,429)]:
    c[y,x,3]=0
# remove pale left fringe of far collar
for y,x in [(149,394),(144,394),(145,394),(146,394),(147,394),(148,394),(150,395),(150,396),(151,397),(151,398),(152,398),(152,399),(153,399),(153,400),(154,400),(154,401)]:
    c[y,x,3]=0
save_pair(c, (388,138,442,176), base+'collar_pants_fix/_work/view/tryC_far.png')
print('saved')
