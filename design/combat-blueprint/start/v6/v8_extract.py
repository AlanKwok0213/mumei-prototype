from PIL import Image
import numpy as np
from scipy import ndimage
im=np.array(Image.open('logo_cut.png').convert('RGBA')).astype(int)
H,W=im.shape[:2]
r,g,b,a=[im[...,i] for i in range(4)]
Y,X=np.mgrid[0:H,0:W]
op=a>30
blue=op&(b>r+15)&(b>50)
reg=(Y>=312)
seed=blue&reg
dil=ndimage.binary_dilation(seed, iterations=6)&op&reg
lab,n=ndimage.label(dil)
keep=np.zeros_like(dil)
for i in range(1,n+1):
    if (seed&(lab==i)).sum()>200: keep|=(lab==i)
# blade polygon (approx), keep silver and dark outline inside
from PIL import ImageDraw
poly=[(553,317),(552,309),(585,302),(590,296),(614,295),(617,302),(648,302),(650,314),(640,321),(690,409),(676,409),(600,352),(566,330)]
m=Image.new('L',(W,H),0); ImageDraw.Draw(m).polygon(poly,fill=255)
pm=np.array(m)>0
blade = pm & op & (Y>=297)
out=im.copy()
mask=keep|blade
out[...,3]=np.where(mask, im[...,3], 0)
Image.fromarray(out.astype('uint8')).save('v8_banner_extract.png')
bg=Image.new('RGBA',(W,H),(255,0,255,255)); bg.alpha_composite(Image.fromarray(out.astype('uint8')))
bg.crop((0,285,1157,409)).save('v8_banner_extract_chk.png')
