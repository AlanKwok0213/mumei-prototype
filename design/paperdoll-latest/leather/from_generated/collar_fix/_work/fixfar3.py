import numpy as np
from PIL import Image
j=np.array(Image.open('parts/leather_jerkin_torso.png').convert('RGBA'))
w=np.array(Image.open('collar_fix/_work/src_on_jerkin.png').convert('RGB'))
out=j.copy()
wi=w.astype(int)
lum=wi.mean(2)
# dark leather, exclude pale neck
leather=(lum<120)&(wi[...,0]+8>=wi[...,2])
H,W=lum.shape
yy,xx=np.mgrid[0:H,0:W]
# top contour of far collar, hand traced from source grid
pts=[(396,147),(400,148),(406,150),(412,152),(418,154),(424,156),(430,158),(436,160)]
def top_at(x):
    if x<=pts[0][0]: return pts[0][1]
    if x>=pts[-1][0]: return pts[-1][1]
    for (x0,y0),(x1,y1) in zip(pts,pts[1:]):
        if x0<=x<=x1:
            t=(x-x0)/(x1-x0)
            return y0+t*(y1-y0)
    return 147
region=(xx>=390)&(xx<=436)&(yy>=132)&(yy<=182)
top=np.array([top_at(x) for x in range(W)])
above=yy < top[xx][None,:].reshape(1,W) if False else None
above=np.zeros((H,W),bool)
for x in range(390,437):
    above[:int(round(top_at(x))), x]=True
# replace region with source leather only, and never keep pixels above collar top
keep=region & leather & ~above
out[region,3]=0
out[keep,:3]=w[keep]
out[keep,3]=255
Image.fromarray(out).save('collar_fix/_work/jerkin_far3.png')
bg=np.zeros((H,W,3),np.uint8); bg[:]=210
al=out[...,3:4]/255.0
vis=(out[...,:3]*al+bg*(1-al)).astype(np.uint8)
Image.fromarray(vis).crop((320,120,460,220)).resize((560,400),Image.NEAREST).save('collar_fix/_work/jerkin_far3_view.png')
# source same crop
Image.open('collar_fix/_work/src_on_jerkin.png').crop((320,120,460,220)).resize((560,400),Image.NEAREST).save('collar_fix/_work/src_collar_view.png')
orig=j
al=orig[...,3:4]/255.0
vis=(orig[...,:3]*al+bg*(1-al)).astype(np.uint8)
Image.fromarray(vis).crop((320,120,460,220)).resize((560,400),Image.NEAREST).save('collar_fix/_work/orig_collar_view.png')
print('kept', int(keep.sum()), 'cleared region', int(region.sum()))
