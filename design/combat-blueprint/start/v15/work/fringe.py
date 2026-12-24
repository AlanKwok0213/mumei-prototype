from PIL import Image
import numpy as np, sys
for f in sys.argv[1:]:
  a=np.asarray(Image.open(f).convert('RGBA')).astype(int)
  R,G,B,A=[a[...,i] for i in range(4)]
  fg=A>0; edge=fg&(A<250)
  mag=(R+B)/2-G
  print(f, a.shape, 'edge',edge.sum(),'edge mag>10',(edge&(mag>10)).sum(),'edge mag>25',(edge&(mag>25)).sum(),'opaque mag>10',(fg&(A>=250)&(mag>10)).sum(), 'semi px',((A>0)&(A<255)).sum())
  # green spill
  gr=G-np.maximum(R,B)
  print('   green>10',(fg&(gr>10)).sum())
  # mean magenta of edge
  print('   mean mag edge', round(mag[edge].mean(),1), ' mean alpha edge', round(A[edge].mean(),1))
