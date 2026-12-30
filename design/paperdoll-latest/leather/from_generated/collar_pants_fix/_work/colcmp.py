import numpy as np
from PIL import Image
pel=np.array(Image.open('collar_pants_fix/_work/pelvis_poly.png').convert('RGBA'))
thL=np.array(Image.open('parts/leather_trousers_thigh_imgL.png').convert('RGBA'))
thR=np.array(Image.open('parts/leather_trousers_thigh_imgR.png').convert('RGBA'))
def mean(a, y0,y1,x0,x1):
    s=a[y0:y1,x0:x1]
    m=s[...,3]>200
    if m.sum()==0: return None
    return tuple(int(v) for v in s[...,:3][m].mean(0)), int(m.sum())
for y0 in range(320,410,15):
    print(y0, 'pel', mean(pel,y0,y0+15,360,430), 'thL', mean(thL,y0,y0+15,330,395), 'thR', mean(thR,y0,y0+15,400,455))
