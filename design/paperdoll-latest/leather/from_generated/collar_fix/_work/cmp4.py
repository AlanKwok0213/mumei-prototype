import numpy as np
from PIL import Image, ImageDraw
bgc=(210,210,210)
def flat(path):
    im=Image.open(path).convert('RGBA')
    bg=Image.new('RGBA', im.size, bgc+(255,))
    bg.alpha_composite(im)
    return bg.convert('RGB')
box=(388,136,442,182)
s=8
ims=[Image.open('collar_fix/_work/src_on_jerkin.png').convert('RGB'), flat('parts/leather_jerkin_torso.png'), flat('collar_fix/_work/jerkin_poly4.png')]
tiles=[]
for im in ims:
    c=im.crop(box).resize(((box[2]-box[0])*s,(box[3]-box[1])*s), Image.NEAREST)
    d=ImageDraw.Draw(c)
    for x in range(box[0], box[2], 2):
        X=(x-box[0])*s
        d.line([(X,0),(X,c.height)], fill=(255,0,255) if x%10==0 else (80,80,80))
        if x%10==0: d.text((X+1,1), str(x), fill=(255,40,40))
    for y in range(box[1], box[3], 2):
        Y=(y-box[1])*s
        d.line([(0,Y),(c.width,Y)], fill=(255,0,255) if y%10==0 else (80,80,80))
        if y%10==0: d.text((1,Y+1), str(y), fill=(255,40,40))
    tiles.append(c)
out=Image.new('RGB',(tiles[0].width, tiles[0].height*3+8),(255,255,255))
for i,t in enumerate(tiles):
    out.paste(t,(0,i*(t.height+4)))
out.save('collar_fix/_work/cmp4.png')
print(out.size)
