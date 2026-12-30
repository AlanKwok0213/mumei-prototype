
import numpy as np
from PIL import Image, ImageDraw
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB')).astype(int)
v5=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_collar_v5.png').convert('RGBA'))
r,g,b=src[...,0],src[...,1],src[...,2]
lum=(r+g+b)/3.0
bg=(src.min(2)>205)&(src.max(2)-src.min(2)<28)
skin=(r>150)&(r-b>45)&(g>110)&(lum>120)
leather=(~bg)&(~skin)&(lum<170)&(r>=b)
print('leather', int(leather.sum()))

def sil(box, path, scale=8):
    x0,y0,x1,y1=box
    h,w=y1-y0,x1-x0
    canvas=np.full((h,w*3+8,3), 240, np.uint8)
    # source rgb
    canvas[:, :w]=src[y0:y1,x0:x1].astype(np.uint8)
    # source leather mask
    m=np.full((h,w,3), 240, np.uint8)
    m[leather[y0:y1,x0:x1]]=(80,50,30)
    canvas[:, w+4:2*w+4]=m
    # v5 alpha
    a=np.full((h,w,3), 240, np.uint8)
    aa=v5[y0:y1,x0:x1,3]>20
    a[aa]=v5[y0:y1,x0:x1,:3][aa]
    canvas[:, 2*w+8:]=a
    im=Image.fromarray(canvas).resize((canvas.shape[1]*scale, canvas.shape[0]*scale), Image.NEAREST)
    im.save(path)

sil((312,134,375,175), base+'collar_pants_fix/_work/view/sil_near.png')
sil((388,136,445,180), base+'collar_pants_fix/_work/view/sil_far.png')
print('ok')
