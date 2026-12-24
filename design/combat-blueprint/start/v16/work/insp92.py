
from PIL import Image
import numpy as np, cv2
def load(p): return np.asarray(Image.open(p).convert('RGBA')).astype(int)
for k in ['japanese','european','chinese']:
    w=np.load(f'p6_wa_{k}.npy').astype(int)
    op=np.load(f'p6_open_{k}.npy')
    ys,xs=np.where(op)
    print(k,'open bbox',xs.min(),xs.max(),ys.min(),ys.max())
    rgb=w[...,:3]; mx=rgb.max(2)
    dark=op&(mx<70)
    print('  dark frac',dark.sum()/op.sum())
    # components of non-dark in opening
    nd=op&~dark
    n,lab,st,_=cv2.connectedComponentsWithStats(nd.astype(np.uint8))
    for i in np.argsort(-st[1:,4])[:5]+1: print('   nondark',st[i].tolist())
