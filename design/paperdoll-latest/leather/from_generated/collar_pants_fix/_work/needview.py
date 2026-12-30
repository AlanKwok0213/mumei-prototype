
import os
os.chdir('/workspace/paperdoll_1228/leather_parts_1230/from_generated')
import numpy as np
from PIL import Image
need=np.load('collar_pants_fix/_work/pel_need.npy')
out=np.load('collar_pants_fix/_work/pel_out.npy')
print('need', need.shape, need.dtype, need.min(), need.max(), 'sum', (need>0).sum())
print('out', out.shape, out.dtype, out.min(), out.max(), 'sum', (out>0).sum())
def save(a, name):
    if a.ndim==2:
        v=np.zeros(a.shape+(3,),np.uint8); v[:]=230
        m=a>0
        v[m]=(180,80,40)
        Image.fromarray(v).crop((300,270,480,460)).resize((360,380), Image.NEAREST).save(name)
    else:
        Image.fromarray(a.astype(np.uint8)).save(name)
save(need, 'collar_pants_fix/_work/view/need.png')
save(out, 'collar_pants_fix/_work/view/out.png')
