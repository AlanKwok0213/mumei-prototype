
import os, sys
os.chdir('/workspace/paperdoll_1228/leather_parts_1230/from_generated')
sys.path.insert(0,'_work')
import assemble as A
import numpy as np
from PIL import Image
P,L=A.load()
j=np.array(Image.open('collar_pants_fix/_work/jerkin_hk.png').convert('RGBA'))
L=dict(L); L['ljer']=Image.fromarray(j)
rest=j
for i in (0,4,8,12):
    le=A.posed_leather(P,L,i)
    pj=np.array(le['ljer'].convert('RGBA'))
    best=None
    for dy in range(-20,30):
        for dx in range(-10,60):
            s=np.roll(np.roll(rest, dy, 0), dx, 1)
            # compare alpha
            d=np.mean(np.abs(s[...,3].astype(int)-pj[...,3].astype(int)))
            if best is None or d<best[0]:
                best=(d,dx,dy)
    print('frame', i, 'best', best)
