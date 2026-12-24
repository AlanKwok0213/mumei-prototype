from PIL import Image
import numpy as np, sys
tag=sys.argv[1]; src=sys.argv[2]
cent={'japanese':(209,93),'european':(222,103),'chinese':(216,113)}
def ch(p):
  r,g,b,al=p
  l=(r+g+b)/3
  if al<128: return ' '
  if r-b>18 and l>28: return 'B'   # brown iris
  if l<22: return '.'
  if l<40: return ':'
  if l<70: return '+'
  if l<110: return '*'
  if l<170: return '#'
  return '@'
for k in ['japanese','european','chinese']:
  a=np.asarray(Image.open(f'{src}/char_{tag}_{k}.png').convert('RGBA')).astype(int)
  ex,ey=cent[k]
  x0,x1,y0,y1=ex-42,ex+42,ey-20,ey+18
  print('==',k,'x',x0,'..',x1)
  print('    '+''.join(str((x//10)%10) if x%5==0 else ' ' for x in range(x0,x1)))
  for y in range(y0,y1):
    print(f'{y:4d}'+''.join(ch(a[y,x]) for x in range(x0,x1)))
