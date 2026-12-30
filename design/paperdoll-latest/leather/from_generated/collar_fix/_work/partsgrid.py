from PIL import Image, ImageDraw
import numpy as np
def grid(im, box, scale, step=10):
    c=im.crop(box).resize(((box[2]-box[0])*scale,(box[3]-box[1])*scale), Image.NEAREST).convert('RGB')
    d=ImageDraw.Draw(c)
    for x in range(box[0]//step*step, box[2], step):
        X=(x-box[0])*scale
        d.line([(X,0),(X,c.height)], fill=(255,0,255) if x%50==0 else (0,200,200))
        if x%50==0: d.text((X+1,1),str(x),fill=(255,0,0))
    for y in range(box[1]//step*step, box[3], step):
        Y=(y-box[1])*scale
        d.line([(0,Y),(c.width,Y)], fill=(255,0,255) if y%50==0 else (0,200,200))
        if y%50==0: d.text((1,Y+1),str(y),fill=(255,0,0))
    return c
def onbg(p):
    im=Image.open(p).convert('RGBA')
    bg=Image.new('RGBA',im.size,(190,190,190,255)); bg.alpha_composite(im)
    return bg
B='/workspace/paperdoll_1228/self_rig_inplace_run/v23/parts/'
tiles=[]
for p in ['parts/leather_trousers_thigh_imgL.png','parts/leather_trousers_thigh_imgR.png',B+'thigh_imgL_short_knee.png',B+'thigh_imgR_arc.png']:
    tiles.append(grid(onbg(p),(300,300,470,530),2))
out=Image.new('RGB',(sum(t.width for t in tiles),tiles[0].height))
x=0
for t in tiles:
    out.paste(t,(x,0)); x+=t.width
out.save('collar_fix/_work/thighs_grid.png')
tiles=[]
for p in ['parts/leather_trousers_shin_imgL.png','parts/leather_trousers_shin_imgR.png',B+'shin_imgL_arc.png',B+'shin_imgR_arc.png']:
    tiles.append(grid(onbg(p),(290,460,470,690),2))
out=Image.new('RGB',(sum(t.width for t in tiles),tiles[0].height))
x=0
for t in tiles:
    out.paste(t,(x,0)); x+=t.width
out.save('collar_fix/_work/shins_grid.png')
print('done')
