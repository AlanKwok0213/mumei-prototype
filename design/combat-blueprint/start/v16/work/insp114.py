
from PIL import Image
import numpy as np
for k in ['chinese','european']:
    w=np.load(f'p6_wa_{k}.npy').astype(int)
    c=np.asarray(Image.open(f'comp16_{k}.png').convert('RGBA')).astype(int)
    ys,xs=np.nonzero(c[...,3]>10); top=ys.min()
    print(k)
    for y in range(top-6, top+12):
        out=[]
        for x in range(c.shape[1]):
            if c[y,x,3]>10 or w[y,x,3]>10:
                out.append(f"{x}:c{tuple(c[y,x])}/w{tuple(w[y,x])}")
        print(y,' '.join(out))
