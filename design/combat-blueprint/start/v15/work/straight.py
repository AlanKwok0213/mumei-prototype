from PIL import Image
import numpy as np, sys
def runs(row):
  fg=row>128; out=[]; s=None
  for x in range(len(fg)):
    if fg[x] and s is None: s=x
    if not fg[x] and s is not None: out.append((s,x-1)); s=None
  if s is not None: out.append((s,len(fg)-1))
  return out
args=sys.argv[1:]
for i in range(0,len(args),3):
  f=args[i]; y0=int(args[i+1]); y1=int(args[i+2])
  a=np.asarray(Image.open(f).convert('RGBA')).astype(int)
  H,W=a.shape[:2]
  R=[];L=[]
  for y in range(y0,y1):
    rr=[r for r in runs(a[y,:,3]) if r[0]>W*0.5]
    if len(rr)==1: L.append((y,rr[0][0])); R.append((y,rr[0][1]))
  for nm,P in [('L',L),('R',R)]:
    P=np.array(P,float)
    k,b=np.polyfit(P[:,0],P[:,1],1); res=P[:,1]-(k*P[:,0]+b)
    print(f,nm,'slope',round(k,4),'resid std px',round(res.std(),2),'max',round(np.abs(res).max(),2))
    print('   ',[(int(p[0]),int(p[1]),round(float(r),1)) for p,r in zip(P[::25],res[::25])])
