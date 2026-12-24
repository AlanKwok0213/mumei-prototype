from PIL import Image
import numpy as np, cv2, sys
tag=sys.argv[1]; src=sys.argv[2]
for k in ['japanese','european','chinese']:
  c=Image.open(f'{src}/char_{tag}_{k}.png').convert('RGBA')
  a=np.asarray(c).astype(int)
  ys,xs=np.where(a[...,3]>128); top=ys.min(); cx=int(np.median(xs[ys<top+150]))
  lum=a[...,:3].mean(2)
  reg=np.zeros(lum.shape,bool); reg[top+60:top+160,cx-80:cx+80]=True
  # mask dark
  dark=(lum<40)&(a[...,3]>200)
  m=(lum>45)&reg&(a[...,3]>200)
  n,lab,st,cen=cv2.connectedComponentsWithStats(m.astype(np.uint8),8)
  print(k,'top',top,'cx',cx)
  for i in range(1,n):
    if st[i,4]>8: print('  ',st[i].tolist(), [round(v,1) for v in cen[i]])
