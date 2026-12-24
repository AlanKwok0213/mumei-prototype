from PIL import Image
import numpy as np, sys
tag=sys.argv[1]; src=sys.argv[2]
cent={'japanese':(209,93),'european':(222,103),'chinese':(216,113)}
for k in ['japanese','european','chinese']:
  a=np.asarray(Image.open(f'{src}/char_{tag}_{k}.png').convert('RGBA')).astype(int)
  ex,ey=cent[k]
  x0,x1,y0,y1=ex-42,ex+42,ey-20,ey+18
  print('==',k)
  print('     '+''.join(str((x//10)%10) if x%10==0 else ' ' for x in range(x0,x1)))
  print('     '+''.join(str(x%10) if x%5==0 else ' ' for x in range(x0,x1)))
  for y in range(y0,y1):
    s=''
    for x in range(x0,x1):
      r,g,b,al=a[y,x]; l=(r+g+b)//3
      s+= ' ' if al<128 else format(min(l//16,15),'x')
    print(f'{y:4d} '+s)
