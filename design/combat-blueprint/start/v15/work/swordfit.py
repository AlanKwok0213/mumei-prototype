from PIL import Image
import numpy as np
c=np.asarray(Image.open('../../v14/chars/char_v14_japanese.png').convert('RGBA')).astype(int)
H,Wd=c.shape[:2]
L=[];R=[];C=[]
for y in range(600,890):
  row=c[y]; fg=np.where(row[:,3]>128)[0]
  fg=fg[fg>300]
  if len(fg)<3: continue
  a,b=fg.min(),fg.max()
  L.append((y,a)); R.append((y,b))
  lum=row[a:b+1,:3].mean(1)
  # highlight ridge: brightest in middle band
  seg=lum[3:-3]
  if len(seg)>3:
    C.append((y,a+3+int(np.argmax(seg))))
for nm,P in [('L',L),('R',R),('C',C)]:
  P=np.array(P,float)
  k,bb=np.polyfit(P[:,0],P[:,1],1)
  res=P[:,1]-(k*P[:,0]+bb)
  k2=np.polyfit(P[:,0],P[:,1],2)
  print(nm,'slope',round(k,4),'resid std',round(res.std(),2),'max',round(abs(res).max(),2),'quad',k2.round(6))
  print('   ',[(int(y),int(x),round(float(r),1)) for (y,x),r in zip(P[::20],res[::20])])
# handle above guard
for y in range(470,590,4):
  row=c[y]
  print(y, [ (x, tuple(row[x][:3]), int(row[x][3])) for x in range(300,345,4)])
