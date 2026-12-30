
import numpy as np
from PIL import Image, ImageDraw
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
v6=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_collar_v6try.png').convert('RGBA'))

def comp(arr):
    bg=np.full(arr.shape[:2]+(3,), 235, np.uint8)
    a=arr[...,3:4].astype(np.float32)/255.0
    return (arr[...,:3].astype(np.float32)*a + bg*(1-a)).astype(np.uint8)

# Candidate G: near outer end rounded by trimming the tapering tip and rounding corners
g=v6.copy()
# remove leftmost taper pixels
for y,x in [(152,323),(153,323),(152,324)]:
    g[y,x,3]=0

# Candidate H: keep length but round the end by adding a short rounded cap downward using collar leather, not a hook
h=v6.copy()
# round left end: make left edge a curve
# add pixels to form rounded outer corner following source curve
adds = [
 (153,322,(86,66,52)),
 (154,323,(78,58,44)),
 (154,324,(70,50,36)),
 (154,325,(74,54,40)),
 (153,324,(74,57,48)),
]
for y,x,col in adds:
    if h[y,x,3]==0:
        h[y,x,:3]=col
        h[y,x,3]=255

# Candidate I far: round top-left point
i=v6.copy()
# trim peak pixel
i[143,395,3]=0
# darken pale underside of far left fold
for y in range(147,160):
    for x in range(394,406):
        if i[y,x,3]>20:
            lum=float(i[y,x,:3].astype(int).mean())
            if lum>120:
                i[y,x,0]=int(i[y,x,0]*0.62)
                i[y,x,1]=int(i[y,x,1]*0.58)
                i[y,x,2]=int(i[y,x,2]*0.55)

def row(imgs, box, path, scale=9):
    x0,y0,x1,y1=box
    parts=[]
    for im in imgs:
        parts.append(im[y0:y1,x0:x1])
        parts.append(np.full((y1-y0,2,3),190,np.uint8))
    both=np.concatenate(parts[:-1], axis=1)
    Image.fromarray(both).resize((both.shape[1]*scale, both.shape[0]*scale), Image.NEAREST).save(path)

row([src, comp(v6), comp(g), comp(h)], (314,140,356,166), base+'collar_pants_fix/_work/view/cand_near.png', 10)
row([src, comp(v6), comp(i)], (388,138,440,172), base+'collar_pants_fix/_work/view/cand_far.png', 10)
print('ok')
