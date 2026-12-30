import sys
sys.path.insert(0,'_work')
import assemble as A
from PIL import Image
import numpy as np
P,L=A.load()
L=dict(L)
def tint(im, color):
    a=np.array(im.convert('RGBA'))
    m=a[:,:,3]>20
    for k in range(3):
        a[:,:,k]=np.where(m, (a[:,:,k].astype(np.int16)*0.35 + color[k]*0.65).clip(0,255), a[:,:,k]).astype(np.uint8)
    return Image.fromarray(a)
L['lthL']=tint(L['lthL'], (40,200,40))
L['lthR']=tint(L['lthR'], (40,80,220))
L['lshL']=tint(L['lshL'], (230,200,30))
L['lshR']=tint(L['lshR'], (220,40,180))
L['lpel']=tint(L['lpel'], (220,30,30))
for i in (0,4,8,12):
    body=dict(A.rig.posed(P,i))
    le=A.posed_leather(P,L,i)
    layers=[(n, le[n] if n in le else body[n]) for n in A.ORDER]
    im,c=A.rig.layers.composite(layers,bg=(242,242,242,255))
    im=im.convert('RGB')
    im.crop((180,300,640,760)).resize((690,690)).save(f'collar_pants_fix/_work/tintleg_{i:02d}.png')
print('ok')
