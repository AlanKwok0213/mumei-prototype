
from PIL import Image
import numpy as np
R='/workspace/mumei-combat-blueprint/start/'
def load(p): return np.asarray(Image.open(p).convert('RGBA')).astype(int)
c=load('comp9_japanese.png')
for y in range(90,150,6):
    print(y,' '.join(f'{x}:'+','.join(map(str,c[y,x])) for x in range(150,200,6)))
print('---eu')
c=load('comp9_european.png'); c7=load('comp7_european.png')
for y in range(80,130,6):
    print(y,' '.join(f'{x}:'+','.join(map(str,c[y,x][:3])) for x in range(170,280,10)))
print('---eu comp7')
for y in range(80,130,6):
    print(y,' '.join(f'{x}:'+','.join(map(str,c7[y,x][:3])) for x in range(170,280,10)))
