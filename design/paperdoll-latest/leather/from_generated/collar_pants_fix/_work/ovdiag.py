
import os, sys
os.chdir('/workspace/paperdoll_1228/leather_parts_1230/from_generated')
sys.path.insert(0,'_work')
import assemble as A
import numpy as np
from PIL import Image
P,L=A.load()
j=np.array(Image.open('collar_pants_fix/_work/jerkin_hk.png').convert('RGBA'))
yy,xx=np.mgrid[0:768,0:768]
print('jerkin bbox', np.where(j[...,3]>0)[1].min(), np.where(j[...,3]>0)[0].min(), np.where(j[...,3]>0)[1].max(), np.where(j[...,3]>0)[0].max())
for ycut in (170,190,210,230,260):
    m=(j[...,3]>0)&(xx<384)&(yy<ycut)
    print('ycut', ycut, 'count', int(m.sum()), 'bbox', (np.where(m)[1].min(), np.where(m)[0].min(), np.where(m)[1].max(), np.where(m)[0].max()) if m.any() else None)
# near arm alpha overlap with jerkin
ua=np.array((L['uaL'] if 'uaL' in L else P['uaL']).convert('RGBA'))
print('keys sample', [k for k in list(L.keys())[:40]])
