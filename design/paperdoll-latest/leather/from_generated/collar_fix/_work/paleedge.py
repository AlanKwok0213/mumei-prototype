import numpy as np
from PIL import Image
p=np.array(Image.open('collar_fix/_work/jerkin_poly5.png').convert('RGBA'))
w=np.array(Image.open('collar_fix/_work/src_on_jerkin.png').convert('RGB'))
print('pale opaque pixels in far collar')
for y in range(142,176):
    row=[]
    for x in range(394,438):
        if p[y,x,3]>30:
            lum=p[y,x,:3].astype(int).mean()
            if lum>150:
                row.append((x,int(lum),int(p[y,x,3]),tuple(int(v) for v in w[y,x])))
    if row:
        print(y,row)
