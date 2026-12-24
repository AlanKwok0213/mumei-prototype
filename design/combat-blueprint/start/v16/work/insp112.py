
from PIL import Image
import numpy as np, cv2
# diff map: where comp differs from wa, show
for k in ['chinese','european','japanese']:
    w=np.load(f'p6_wa_{k}.npy').astype(int)
    c=np.asarray(Image.open(f'comp16_{k}.png').convert('RGBA')).astype(int)
    d=np.abs(w-c).sum(2)
    diff=d>60
    n,lab,st,_=cv2.connectedComponentsWithStats(diff.astype(np.uint8),8)
    comps=sorted([st[i].tolist() for i in range(1,n) if st[i,4]>=6], key=lambda s:s[1])
    print(k,'diff comps',len(comps))
    for s in comps[:25]: print('  ',s)
