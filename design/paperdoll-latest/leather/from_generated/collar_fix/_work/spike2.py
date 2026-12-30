import numpy as np
from PIL import Image
j=np.array(Image.open('parts/leather_jerkin_torso.png').convert('RGBA'))
w=np.array(Image.open('collar_fix/_work/src_on_jerkin.png').convert('RGB'))
print('ORIGINAL far collar spans')
for y in range(136,176):
    xs=np.where(j[y,386:445,3]>40)[0]+386
    # split components
    if len(xs)==0:
        print(y,'none'); continue
    groups=[]
    s=xs[0]; p=xs[0]
    for x in xs[1:]:
        if x>p+1:
            groups.append((int(s),int(p))); s=x
        p=x
    groups.append((int(s),int(p)))
    print(y, groups)
