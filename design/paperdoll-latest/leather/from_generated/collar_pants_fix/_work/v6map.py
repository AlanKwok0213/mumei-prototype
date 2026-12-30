
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
v6=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_collar_v6try.png').convert('RGBA'))
print('near v6')
for y in range(146,158):
    s=''
    cols=[]
    for x in range(320,336):
        if v6[y,x,3]>20:
            s+='#'
            cols.append('%d:%d,%d,%d'%(x,v6[y,x,0],v6[y,x,1],v6[y,x,2]))
        else:
            s+='.'
    print(y, s, ' '.join(cols[:8]))
print('far v6 left')
for y in range(142,156):
    s=''
    cols=[]
    for x in range(392,410):
        if v6[y,x,3]>20:
            s+='#'
            cols.append('%d:%d,%d,%d'%(x,v6[y,x,0],v6[y,x,1],v6[y,x,2]))
        else:
            s+='.'
    print(y, s, ' '.join(cols[:10]))
