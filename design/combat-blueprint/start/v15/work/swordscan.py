from PIL import Image
import numpy as np
c=np.asarray(Image.open('../../v14/chars/char_v14_japanese.png').convert('RGBA')).astype(int)
H,Wd=c.shape[:2]
for y in range(480,H,8):
  row=c[y]
  fg=row[:,3]>128
  runs=[]; s=None
  for x in range(Wd):
    if fg[x] and s is None: s=x
    if (not fg[x]) and s is not None: runs.append((s,x-1)); s=None
  if s is not None: runs.append((s,Wd-1))
  sw=[r for r in runs if r[1]>300 and r[0]>250]
  out=[]
  for (a,b) in sw:
    prof=''.join(format(min(int(row[x][:3].mean())//16,15),'x') for x in range(a,b+1))
    out.append((a,b,prof))
  print(y, runs[:1], out)
