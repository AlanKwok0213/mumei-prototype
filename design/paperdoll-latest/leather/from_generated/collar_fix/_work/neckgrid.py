from PIL import Image, ImageDraw
def grid(im, box, scale, step=2):
    c=im.crop(box).resize(((box[2]-box[0])*scale,(box[3]-box[1])*scale), Image.NEAREST).convert('RGB')
    d=ImageDraw.Draw(c)
    for x in range(box[0], box[2], step):
        X=(x-box[0])*scale
        d.line([(X,0),(X,c.height)], fill=(255,0,255) if x%10==0 else (0,140,140))
        if x%10==0: d.text((X+1,1),str(x),fill=(255,0,0))
    for y in range(box[1], box[3], step):
        Y=(y-box[1])*scale
        d.line([(0,Y),(c.width,Y)], fill=(255,0,255) if y%10==0 else (0,140,140))
        if y%10==0: d.text((1,Y+1),str(y),fill=(255,0,0))
    return c
im=Image.open('collar_fix/_work/src_on_jerkin.png')
grid(im,(320,130,450,210),6).save('collar_fix/_work/neckgrid_src.png')
j=Image.open('parts/leather_jerkin_torso.png').convert('RGBA')
bg=Image.new('RGBA', j.size, (210,210,210,255))
bg.alpha_composite(j)
grid(bg.convert('RGB'),(320,130,450,210),6).save('collar_fix/_work/neckgrid_j.png')
print('ok')
