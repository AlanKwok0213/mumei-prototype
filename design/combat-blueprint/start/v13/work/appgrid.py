
from PIL import Image, ImageDraw
import numpy as np
im=Image.open('../../v12/05_appearance_v12.png').convert('RGB')
print(im.size)
x0,y0=150,140
c=im.crop((x0,y0,850,1000))
d=ImageDraw.Draw(c)
for X in range(x0,850,20):
    d.line([(X-x0,0),(X-x0,c.height)],fill=(255,0,0)); d.text((X-x0+1,2),str(X),fill=(255,0,0))
for Y in range(y0,1000,20):
    d.line([(0,Y-y0),(c.width,Y-y0)],fill=(0,255,255)); d.text((2,Y-y0+1),str(Y),fill=(0,255,255))
c.save('app_grid.png')
A=np.asarray(im).astype(int)
for Y in [880,890,900,910,920,930]:
    print(Y,[tuple(A[Y,x]) for x in range(300,700,40)])
