
from PIL import Image
import numpy as np, cv2
a=np.asarray(Image.open('comp6_european.png').convert('RGBA')).astype(int)
rgb=a[...,:3]
# grayish: low saturation, mid value, in head
sat=rgb.max(2)-rgb.min(2)
g=(sat<25)&(rgb.mean(2)>60)&(rgb.mean(2)<190)&(a[...,3]>100)
g[300:]=False
n,lab,st,_=cv2.connectedComponentsWithStats(g.astype(np.uint8),8)
for i in range(1,n):
    if st[i,4]>15: print(tuple(int(v) for v in st[i,:4]),int(st[i,4]), a[st[i,1]+st[i,3]//2, st[i,0]+st[i,2]//2].tolist())
