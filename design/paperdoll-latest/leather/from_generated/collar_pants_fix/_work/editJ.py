
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
v6=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_collar_v6try.png').convert('RGBA'))

def comp(arr):
    bg=np.full(arr.shape[:2]+(3,), 235, np.uint8)
    a=arr[...,3:4].astype(np.float32)/255.0
    return (arr[...,:3].astype(np.float32)*a + bg*(1-a)).astype(np.uint8)

def put(im,y,x,col):
    im[y,x,:3]=col
    im[y,x,3]=255

# J: rounded near end, connected downward curve
j=v6.copy()
put(j,154,323,(92,70,54))
put(j,154,324,(78,58,44))
put(j,154,325,(70,50,36))
put(j,154,326,(68,48,34))
put(j,155,325,(82,60,44))
put(j,155,326,(74,54,40))
put(j,155,327,(70,50,36))

# K: smaller rounded end
k=v6.copy()
put(k,154,323,(88,66,50))
put(k,154,324,(74,54,40))
put(k,154,325,(68,48,34))
put(k,153,323,(74,57,48))

# L: round by cutting tip and adding one lower pixel
l=v6.copy()
l[153,323,3]=0
put(l,154,324,(80,60,46))
put(l,154,325,(72,52,38))

def row(imgs, box, path, scale=12):
    x0,y0,x1,y1=box
    parts=[]
    for im in imgs:
        parts.append(im[y0:y1,x0:x1])
        parts.append(np.full((y1-y0,2,3),190,np.uint8))
    both=np.concatenate(parts[:-1], axis=1)
    Image.fromarray(both).resize((both.shape[1]*scale, both.shape[0]*scale), Image.NEAREST).save(path)

row([src, comp(v6), comp(j), comp(k), comp(l)], (316,142,350,162), base+'collar_pants_fix/_work/view/cand_near2.png', 12)

# far candidate I
i=v6.copy()
i[143,395,3]=0
for y in range(147,160):
    for x in range(394,406):
        if i[y,x,3]>20:
            lum=float(i[y,x,:3].astype(int).mean())
            if lum>120:
                i[y,x,0]=int(i[y,x,0]*0.62)
                i[y,x,1]=int(i[y,x,1]*0.58)
                i[y,x,2]=int(i[y,x,2]*0.55)
row([src, comp(v6), comp(i)], (388,138,442,174), base+'collar_pants_fix/_work/view/cand_far2.png', 10)
Image.fromarray(i).save(base+'collar_pants_fix/_work/jerkin_far_i.png')
print('ok')
