import assemble as A
from PIL import Image
import numpy as np
P,L=A.load()
for lk,bk in [('lshR','shR'),('lthR','thR'),('lthL','thL'),('lshL','shL')]:
  for i in [0,4,8]:
    body=dict(A.rig.posed(P,i)); leath=A.posed_leather(P,L,i)
    b=np.array(body[bk].convert('RGBA'))[:,:,3]>20
    l=np.array(leath[lk].convert('RGBA'))[:,:,3]>20
    print(i, lk, 'unc', int((b&~l).sum()), 'out', int((l&~b).sum()), 'body', int(b.sum()))
im=A.rig.render(P,0).convert('RGBA')
leath=A.posed_leather(P,L,0)
im.alpha_composite(leath['lshR'].convert('RGBA'))
im.convert('RGB').save('full_lshR.png')
