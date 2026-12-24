from PIL import Image
import numpy as np, sys
src=sys.argv[1]; tag=sys.argv[2]
ims=[]
for k in ['japanese','european','chinese']:
  c=Image.open(f'{src}/char_{tag}_{k}.png').convert('RGBA')
  a=np.asarray(c)[...,3]; ys,xs=np.where(a>128); top=ys.min(); cx=int(np.median(xs[ys<top+150]))
  ims.append(c.crop((cx-130,top-5,cx+130,top+230)))
for nm,bgc in [('dark',(20,24,30)),('light',(235,225,200))]:
  o=Image.new('RGBA',(260*3,235),bgc+(255,))
  for i,t in enumerate(ims): o.alpha_composite(t,(i*260,0))
  o.convert('RGB').resize((780*2,235*2),Image.LANCZOS).save(f'heads_{tag}_{nm}.png')
