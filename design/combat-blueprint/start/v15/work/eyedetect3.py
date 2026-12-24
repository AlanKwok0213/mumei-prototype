from PIL import Image
import numpy as np, cv2, sys
tag=sys.argv[1]; src=sys.argv[2]
cent={'japanese':(209,93),'european':(222,103),'chinese':(216,113)}
for k in ['japanese','european','chinese']:
  c=Image.open(f'{src}/char_{tag}_{k}.png').convert('RGBA')
  a=np.asarray(c).astype(int)
  ex,ey=cent[k]
  for side,(x0,x1) in {'L':(ex-45,ex-2),'R':(ex+2,ex+45)}.items():
    y0=ey-22; y1=ey+22
    sub=a[y0:y1,x0:x1]
    R,G,B=sub[...,0],sub[...,1],sub[...,2]
    lum=sub[...,:3].mean(2)
    m=((R-B>18)&(lum>28)&(lum<170)).astype(np.uint8)
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8))
    n,lab,st,cen=cv2.connectedComponentsWithStats(m,8)
    if n<2: print(k,side,'none'); continue
    best=1+np.argmax(st[1:,4])
    comp=lab==best
    print(k,side,'bbox x',st[best,0]+x0,'y',st[best,1]+y0,'w',st[best,2],'h',st[best,3],'area',st[best,4])
    rows=[]
    for yy in range(comp.shape[0]):
      xs=np.where(comp[yy])[0]
      if len(xs): rows.append((yy+y0, int(xs.min()+x0), int(xs.max()+x0)))
    print('   ',rows)
