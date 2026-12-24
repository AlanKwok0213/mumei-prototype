
from PIL import Image
import numpy as np
outs=[]
for k in ['japanese','european','chinese']:
  a=np.asarray(Image.open(f'comp17d2_{k}.png').convert('RGBA')).astype(int)
  v=np.asarray(Image.open(f'../../v15/chars/char_v15_{k}.png').convert('RGBA')).astype(int)
  d=(np.abs(a[40:]-v).sum(2)>8)
  vis=np.full(v.shape[:2]+(3,),255,np.uint8)
  vis[v[...,3]>10]=[200,200,200]
  vis[d]=[255,0,0]
  # mark rows 330 and 380
  vis[330,:]=[0,0,255]; vis[380,:]=[0,160,0]
  outs.append(vis[250:])
H=max(o.shape[0] for o in outs)
outs=[np.pad(o,((0,H-o.shape[0]),(0,6),(0,0)),constant_values=128) for o in outs]
im=Image.fromarray(np.concatenate(outs,1)); im.thumbnail((1400,1000)); im.save('insp122.png')
