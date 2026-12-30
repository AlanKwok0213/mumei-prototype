import numpy as np
from PIL import Image
o=np.array(Image.open('collar_fix/_work/jerkin_poly2.png').convert('RGBA'))
j=np.array(Image.open('parts/leather_jerkin_torso.png').convert('RGBA'))
for y in range(150,190):
    xs=[]
    for x in range(380,420):
        if o[y,x,3]<20 and j[y,x,3]>20:
            xs.append(x)
    if xs:
        print(y, xs[0], xs[-1], 'n', len(xs), 'orig', tuple(int(v) for v in j[y,xs[len(xs)//2]]))
