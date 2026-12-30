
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

e=v6.copy()
# rounded near outer lip, dark leather continuation of the collar end
lip = {
 (154,323):(78,58,46),
 (154,324):(70,50,38),
 (154,325):(66,46,34),
 (154,326):(72,52,38),
 (155,324):(86,64,48),
 (155,325):(74,54,40),
 (155,326):(68,48,34),
 (155,327):(80,58,42),
 (156,326):(90,68,50),
 (156,327):(78,56,40),
}
for (y,x),col in lip.items():
    e[y,x,:3]=col
    e[y,x,3]=255

# far: soften top-left spike by rounding corner, darken pale left/underside
# top corner y143 x395 is the peak; leave if source has it, but round by adding? 
# darken pale pixels on far collar left underside
pale_dark = []
for y in range(143,158):
    for x in range(394,406):
        if e[y,x,3]>20:
            lum=e[y,x,:3].astype(int).mean()
            if lum>140:
                pale_dark.append((y,x,tuple(int(v) for v in e[y,x,:3])))
print('pale far left', pale_dark)

save_pair(e, (314,140,360,168), base+'collar_pants_fix/_work/view/tryE_near.png')
save_pair(v6, (314,140,360,168), base+'collar_pants_fix/_work/view/v6_near.png')
Image.fromarray(e).save(base+'collar_pants_fix/_work/jerkin_collar_v7try.png')
