import sys
sys.path.insert(0,'_work')
import assemble as A
import numpy as np
from PIL import Image, ImageDraw
P,L=A.load()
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
cols={'lpel':(255,0,0),'lthL':(0,255,0),'lthR':(0,0,255),'lshL':(255,255,0),'lshR':(255,0,255),'ljer':(0,255,255),'lfoL':(255,128,0),'lfoR':(128,0,255)}
tiles=[]
for i in (0,4,8,12):
    le=A.posed_leather(P,L,i)
    im,_,_=A.assemble_frame(P,L,i)
    arr=np.array(im.convert('RGB')).astype(int)
    vis=arr.copy()
    for n,col in cols.items():
        a=np.array(le[n])[...,3]>40
        edge=(a & ~np.roll(a,1,0)) | (a & ~np.roll(a,-1,0)) | (a & ~np.roll(a,1,1)) | (a & ~np.roll(a,-1,1))
        vis[edge]=col
    tiles.append(grid(Image.fromarray(vis.astype(np.uint8)),(300,270,500,560),2,20))
out=Image.new('RGB',(sum(t.width for t in tiles),tiles[0].height))
x=0
for t in tiles:
    out.paste(t,(x,0)); x+=t.width
out.save('collar_fix/_work/owners.png')
print('saved')
