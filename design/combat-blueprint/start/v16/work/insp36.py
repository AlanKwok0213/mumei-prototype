
from PIL import Image
import numpy as np, cv2
R='/workspace/mumei-combat-blueprint/start/'
k='japanese'
c=np.asarray(Image.open(f'comp6_{k}.png').convert('RGBA')).astype(int)
v=np.asarray(Image.open(R+f'v15/chars/char_v15_{k}.png').convert('RGBA')).astype(int)
w=np.load(f'p6_wa_{k}.npy')
print('c',c.shape,'v',v.shape,'w',w.shape)
for name,a in [('c',c),('v',v)]:
    off=40 if name=='c' else 0
    for y in range(40,110,8):
        print(name,y,' '.join(f'{a[y,x,0]},{a[y,x,1]},{a[y,x,2]},{a[y,x,3]}' for x in range(190,280,8)))
