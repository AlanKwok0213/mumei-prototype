import numpy as np
from PIL import Image
j=np.array(Image.open('parts/leather_jerkin_torso.png').convert('RGBA'))
p3=np.array(Image.open('collar_fix/_work/jerkin_poly3.png').convert('RGBA'))
p4=np.array(Image.open('collar_fix/_work/jerkin_poly4.png').convert('RGBA'))
w=np.array(Image.open('collar_fix/_work/src_on_jerkin.png').convert('RGB'))
for name,a in [('orig',j),('p3',p3),('p4',p4)]:
    print('==',name)
    for y in range(140,162):
        xs=np.where(a[y,390:420,3]>40)[0]+390
        if len(xs)==0:
            print(y,'none'); continue
        print(y, int(xs.min()), int(xs.max()), 'rgb', tuple(int(v) for v in a[y,xs.min(),:3]), 'src', tuple(int(v) for v in w[y,xs.min()]))
