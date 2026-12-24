
from PIL import Image, ImageDraw
import numpy as np
ims=[]
for f in ['jp_ab2_cut.png','eu_ab1_cut.png','cn_ab2_cut.png']:
    im=Image.open(f).convert('RGBA')
    c=im.crop((0,0,im.width,int(im.height*0.32)))
    bg=Image.new('RGBA',c.size,(230,215,185,255)); bg.alpha_composite(c)
    d=ImageDraw.Draw(bg)
    for y in range(0,bg.height,20):
        d.line([(0,y),(bg.width,y)],fill=(255,0,0,90)); d.text((2,y),str(y),fill=(255,0,0))
    for x in range(0,bg.width,20):
        d.line([(x,0),(x,bg.height)],fill=(0,0,255,60))
        if x%40==0: d.text((x,bg.height-12),str(x),fill=(0,0,255))
    ims.append(bg)
W=sum(i.width for i in ims)+20; H=max(i.height for i in ims)
out=Image.new('RGB',(W,H),(255,255,255)); x=0
for i in ims: out.paste(i.convert('RGB'),(x,0)); x+=i.width+10
out.save('cuts_head_grid.png')
print(out.size)
