from PIL import Image, ImageDraw
im=Image.open('collar_fix/_work/src_on_jerkin.png').convert('RGB')
box=(300,270,480,520)
scale=4
c=im.crop(box).resize(((box[2]-box[0])*scale,(box[3]-box[1])*scale), Image.NEAREST)
d=ImageDraw.Draw(c)
for x in range(box[0], box[2], 5):
    X=(x-box[0])*scale
    d.line([(X,0),(X,c.height)], fill=(255,0,255) if x%20==0 else (0,110,110))
    if x%20==0: d.text((X+1,1),str(x),fill=(255,0,0))
for y in range(box[1], box[3], 5):
    Y=(y-box[1])*scale
    d.line([(0,Y),(c.width,Y)], fill=(255,0,255) if y%20==0 else (0,110,110))
    if y%20==0: d.text((1,Y+1),str(y),fill=(255,0,0))
c.save('collar_pants_fix/_work/srcpel2.png')
print(c.size)
