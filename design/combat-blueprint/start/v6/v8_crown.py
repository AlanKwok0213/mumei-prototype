from PIL import Image
import numpy as np
from scipy import ndimage
im=np.array(Image.open('logo_cut.png').convert('RGBA')).astype(int)
H,W=im.shape[:2]
r,g,b,a=[im[...,i] for i in range(4)]
Y,X=np.mgrid[0:H,0:W]
op=a>30
# crown candidate: opaque, not blue, in crown box, warm or dark brown outline
blue=(b>r+15)&(b>50)
box=(X<200)&(Y>135)&(Y<332)
cand=op&box&~blue
# remove letter pixels: letters are near-black neutral with silver; crown dark parts are brown (r>g>b)
# keep components connected to gold
gold=op&(r>120)&(r-b>45)
lab,n=ndimage.label(ndimage.binary_dilation(cand,iterations=1))
keep=np.zeros_like(cand)
for i in range(1,n+1):
    comp=lab==i
    if (comp&gold&(X<175)).sum()>50: keep|=comp
keep&=cand
print(keep.sum())
out=im.copy(); out[...,3]=np.where(keep,a,0)
bg=Image.new('RGBA',(W,H),(255,0,255,255)); bg.alpha_composite(Image.fromarray(out.astype('uint8')))
bg.crop((0,130,240,345)).resize((480,430), Image.NEAREST).save('v8_crown_mask_chk.png')
Image.fromarray(out.astype('uint8')).save('v8_crown_mask.png')
