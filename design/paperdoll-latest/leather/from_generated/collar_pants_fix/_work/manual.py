
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
def comp(im):
    bg=np.full(im.shape[:2]+(3,),235,np.uint8)
    al=im[...,3:4].astype(np.float32)/255
    return (im[...,:3].astype(np.float32)*al+bg*(1-al)).astype(np.uint8)
v6=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_collar_v6try.png').convert('RGBA'))
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))

def setp(m,y,x,rgb,a=255):
    m[y,x,:3]=rgb
    m[y,x,3]=a

dark=(55,38,28)
# H: blunt rounded end by trimming point and adding soft corner pixels within tip height
H=v6.copy()
H[152,323,3]=0
H[153,323,3]=0
setp(H,151,324,(70,52,40),220)
setp(H,152,324,(62,44,32),255)
setp(H,153,324,(58,40,30),255)
setp(H,153,325,(70,50,36),255)
# I: rounded by partial alpha around tip, keep extent
I=v6.copy()
I[151,324,3]=210
I[152,323,3]=160
I[153,323,3]=200
setp(I,153,324,(80,58,42),255)
setp(I,154,324,(70,50,36),140)
setp(I,154,325,(78,56,40),180)
# J: cut tip back to x325 and round
J=v6.copy()
for y,x in [(151,324),(152,323),(152,324),(153,323),(153,324)]:
    J[y,x,3]=0
setp(J,150,325,(78,58,44),230)
setp(J,151,325,(64,46,34),255)
setp(J,152,325,(58,40,30),255)
setp(J,153,325,(70,50,36),230)
setp(J,152,326,(62,44,32),255)

cands=[H,I,J]
for n,im in zip('HIJ', cands):
    Image.fromarray(im).save(base+f'collar_pants_fix/_work/man_{n}.png')
box=(318,146,336,158)
x0,y0,x1,y1=box
parts=[src[y0:y1,x0:x1], comp(v6)[y0:y1,x0:x1]]+[comp(im)[y0:y1,x0:x1] for im in cands]
gap=np.full((y1-y0,1,3),80,np.uint8)
row=parts[0]
for p in parts[1:]:
    row=np.concatenate([row,gap,p],axis=1)
Image.fromarray(row).resize((row.shape[1]*12,row.shape[0]*12), Image.NEAREST).save(base+'collar_pants_fix/_work/view/manual.png')
