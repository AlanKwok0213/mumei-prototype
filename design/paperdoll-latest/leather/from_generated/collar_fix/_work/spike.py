import numpy as np
from PIL import Image, ImageDraw
out=np.array(Image.open('collar_fix/_work/jerkin_far2.png').convert('RGBA'))
w=np.array(Image.open('collar_fix/_work/src_on_jerkin.png').convert('RGB'))
# find opaque pixels that are skin-like in far collar top
for y in range(132,165):
    xs=np.where(out[y,385:445,3]>20)[0]+385
    if len(xs)==0: continue
    cols=[]
    for x in xs:
        if out[y,x,0]>140:
            cols.append((int(x),tuple(int(v) for v in out[y,x]), tuple(int(v) for v in w[y,x])))
    print(y,'span',xs.min(),xs.max(),'light',cols[:8])
