from PIL import Image, ImageDraw
import numpy as np
def grid(im, box, scale, step=5):
    c=im.crop(box).resize(((box[2]-box[0])*scale,(box[3]-box[1])*scale), Image.NEAREST).convert('RGB')
    d=ImageDraw.Draw(c)
    for x in range(box[0]//step*step, box[2], step):
        X=(x-box[0])*scale
        d.line([(X,0),(X,c.height)], fill=(255,0,255) if x%20==0 else (0,180,180))
        if x%20==0: d.text((X+1,1),str(x),fill=(255,0,0))
    for y in range(box[1]//step*step, box[3], step):
        Y=(y-box[1])*scale
        d.line([(0,Y),(c.width,Y)], fill=(255,0,255) if y%20==0 else (0,180,180))
        if y%20==0: d.text((1,Y+1),str(y),fill=(255,0,0))
    return c
j=Image.open('parts/leather_jerkin_torso.png').convert('RGBA')
bg=Image.new('RGBA',j.size,(210,210,210,255)); bg.alpha_composite(j)
a=grid(bg,(380,125,450,195),6)
w=grid(Image.open('collar_fix/_work/src_on_jerkin.png'),(380,125,450,195),6)
out=Image.new('RGB',(a.width+w.width,a.height))
out.paste(a,(0,0)); out.paste(w,(a.width,0))
out.save('collar_fix/_work/fargrid.png')
print('done')
