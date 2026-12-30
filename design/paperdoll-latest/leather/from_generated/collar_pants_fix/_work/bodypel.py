import numpy as np
from PIL import Image, ImageDraw
B='/workspace/paperdoll_1228/self_rig_inplace_run/v23/parts/'
names={'briefs':'briefs.png','thL':'thigh_imgL_arc_inner.png','thR':'thigh_imgR_arc.png'}
canvas=Image.new('RGBA',(768,768),(200,200,200,255))
cols={'briefs':(255,0,0,90),'thL':(0,180,0,90),'thR':(0,0,255,90)}
for k,fn in names.items():
    im=np.array(Image.open(B+fn).convert('RGBA'))
    print(k, 'bbox', Image.fromarray(im).getbbox(), 'opaque', int((im[...,3]>20).sum()))
# composite leather thighs and pelvis outlines
parts={
 'pel':'parts/leather_trousers_pelvis_briefs.png',
 'thL':'parts/leather_trousers_thigh_imgL.png',
 'thR':'parts/leather_trousers_thigh_imgR.png',
}
base=Image.new('RGBA',(768,768),(210,210,210,255))
for k,fn in parts.items():
    base.alpha_composite(Image.open(fn).convert('RGBA'))
c=base.convert('RGB').crop((300,270,480,540)).resize((540,810), Image.NEAREST)
d=ImageDraw.Draw(c)
box=(300,270,480,540); scale=3
for x in range(box[0], box[2], 10):
    X=(x-box[0])*scale
    d.line([(X,0),(X,c.height)], fill=(255,0,255))
    d.text((X+1,1),str(x),fill=(255,0,0))
for y in range(box[1], box[3], 10):
    Y=(y-box[1])*scale
    d.line([(0,Y),(c.width,Y)], fill=(255,0,255))
    d.text((1,Y+1),str(y),fill=(255,0,0))
c.save('collar_pants_fix/_work/rest_pants.png')
