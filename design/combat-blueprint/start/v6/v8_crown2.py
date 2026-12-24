from PIL import Image
import numpy as np
im=np.array(Image.open('v8_crown_mask.png')).astype(int)
H,W=im.shape[:2]
best=None
for c2 in range(200,250):
    # compare alpha of left and mirrored right over crown rows
    diff=0;cnt=0
    for x in range(0,80):
        xl=c2-x; xr=c2+x
        if xr>=W: continue
        A=im[135:330,xl,3]>60; B=im[135:330,xr,3]>60
        diff+=(A!=B).sum(); cnt+=len(A)
    if best is None or diff<best[0]: best=(diff,c2)
print(best)
c2=best[1]
out=im.copy()
for x in range(c2+1, W):
    src=c2-(x-c2)
    if src>=0: out[:,x]=im[:,src]
    else: out[:,x]=0
# also clear anything right of mirror extent
Image.fromarray(out.astype('uint8')).save('v8_crown_sym.png')
bg=Image.new('RGBA',(W,H),(255,0,255,255)); bg.alpha_composite(Image.fromarray(out.astype('uint8')))
bg.crop((0,130,240,345)).resize((480,430), Image.NEAREST).save('v8_crown_sym_chk.png')
