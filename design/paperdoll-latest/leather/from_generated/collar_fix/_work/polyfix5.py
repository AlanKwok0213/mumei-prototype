import numpy as np
from PIL import Image, ImageDraw
j=np.array(Image.open('parts/leather_jerkin_torso.png').convert('RGBA'))
p3=np.array(Image.open('collar_fix/_work/jerkin_poly3.png').convert('RGBA'))
yy=np.arange(j.shape[0])[:,None]
cleared=(j[...,3]>20)&(p3[...,3]<20)
rest=p3.copy()
sel=cleared & (yy>=162)
rest[sel]=j[sel]
Image.fromarray(rest).save('collar_fix/_work/jerkin_poly5.png')
print('restored', int(sel.sum()), 'left cleared', int((cleared & (yy<162)).sum()))
bgc=(210,210,210,255)
def flat(arr):
    im=Image.fromarray(arr)
    bg=Image.new('RGBA', im.size, bgc)
    bg.alpha_composite(im)
    return bg.convert('RGB')
box=(330,130,450,200)
s=6
tiles=[]
for im in [Image.open('collar_fix/_work/src_on_jerkin.png').convert('RGB'), flat(j), flat(rest)]:
    c=im.crop(box).resize(((box[2]-box[0])*s,(box[3]-box[1])*s), Image.NEAREST)
    tiles.append(c)
out=Image.new('RGB',(tiles[0].width*3+8, tiles[0].height),(255,255,255))
for i,t in enumerate(tiles):
    out.paste(t,(i*(t.width+4),0))
out.save('collar_fix/_work/cmp5.png')
