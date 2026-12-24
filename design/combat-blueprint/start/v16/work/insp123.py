
from PIL import Image
import numpy as np, cv2
def comp(a,bg):
    a=a.astype(float); al=a[...,3:4]/255
    return (a[...,:3]*al+np.array(bg)*(1-al)).astype(np.uint8)
for k in ['japanese','european','chinese']:
  a=np.asarray(Image.open(f'comp17d2_{k}.png').convert('RGBA')).astype(int)
  v=np.asarray(Image.open(f'../../v15/chars/char_v15_{k}.png').convert('RGBA')).astype(int)
  d=(np.abs(a[40:]-v).sum(2)>8)
  d[:385]=False
  # ignore edge band of v15 silhouette
  fg=(v[...,3]>10).astype(np.uint8)
  dist=cv2.distanceTransform(fg,cv2.DIST_L2,3)
  distbg=cv2.distanceTransform(1-fg,cv2.DIST_L2,3)
  edge=(dist<4)|(distbg<4)
  interior=d&~edge
  n,lab,st,_=cv2.connectedComponentsWithStats(interior.astype(np.uint8),8)
  print(k,'interior diff px',interior.sum(),'edge diff px',(d&edge).sum())
  for i in range(1,n):
    if st[i,4]>=5: print('  ',st[i].tolist())
