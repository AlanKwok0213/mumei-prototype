
from PIL import Image, ImageDraw
import numpy as np, cv2
im=Image.open('../../v12/04_identity_v12.png').convert('RGB')
c=im.crop((1380,260,1800,760))
d=ImageDraw.Draw(c)
for X in range(1380,1800,20):
    d.line([(X-1380,0),(X-1380,500)],fill=(255,0,0)); d.text((X-1380+1,2),str(X),fill=(255,0,0))
for Y in range(260,760,20):
    d.line([(0,Y-260),(420,Y-260)],fill=(0,0,255)); d.text((2,Y-260+1),str(Y),fill=(0,0,255))
c.save('sum_grid.png')
A=np.asarray(im).astype(int)
print('below feet:')
for Y in range(680,730,3):
    print(Y,[tuple(A[Y,x]) for x in range(1490,1660,20)])
print('left/right of figure at 500:')
print([ (x,tuple(A[500,x])) for x in range(1420,1760,15)])
