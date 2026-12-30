
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
hk=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_hk.png').convert('RGBA'))
off=np.array(Image.open(base+'parts/leather_jerkin_torso.png').convert('RGBA'))
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
op=hk[...,3]>200
d=np.abs(hk[...,:3].astype(int)-src.astype(int)).sum(2)
print('opaque', int(op.sum()), 'diff>30', int((op&(d>30)).sum()), 'diff>60', int((op&(d>60)).sum()), 'mean', float(d[op].mean()))
vis=src.copy()
vis[op & (d>40)]=[255,0,0]
Image.fromarray(vis[125:325,310:455]).resize((435,600), Image.NEAREST).save(base+'collar_pants_fix/_work/view/coldiff.png')
print('hk vs off', int(np.any(hk!=off,axis=2).sum()))
