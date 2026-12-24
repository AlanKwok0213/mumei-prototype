
from PIL import Image
import numpy as np
R='/workspace/mumei-combat-blueprint/start/'
k='european'
a=np.asarray(Image.open(f'comp6_{k}.png').convert('RGBA')).astype(int)
v=np.asarray(Image.open(R+f'v15/chars/char_v15_{k}.png').convert('RGBA')).astype(int)
wa=np.load(f'p6_wa_{k}.npy').astype(int)
hood=np.load(f'p6_hood_{k}.npy'); op=np.load(f'p6_open_{k}.npy')
# blob around x 230-260, y 40-90 padded
for y in range(45,100,3):
    row=''
    for x in range(215,275,3):
        row+=f"{a[y,x,3]:3d} "
    print(y,row)
print('v15 alpha (unpadded y-40)')
for y in range(45,100,3):
    row=''
    for x in range(215,275,3):
        row+=f"{v[y-40,x,3]:3d} "
    print(y,row)
print('colors c6 / v15 / wa at blob')
for (y,x) in [(60,240),(65,242),(70,240),(75,238),(55,245)]:
    print(y,x,'c6',a[y,x].tolist(),'v15',v[y-40,x].tolist(),'wa',wa[y,x].tolist(),'hood',hood[y,x],'open',op[y,x])
