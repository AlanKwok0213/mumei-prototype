
import numpy as np
from PIL import Image
from collections import deque
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB')).astype(int)
v6=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_collar_v6try.png').convert('RGBA'))
r,g,b=src[...,0],src[...,1],src[...,2]
lum=(r+g+b)/3.0
bg=(src.min(2)>210)&(src.max(2)-src.min(2)<26)
skin=(r>175)&(r-b>30)&(g>130)&(lum>150)
# collar candidate: not bg, not bright skin, brown
cand=(~bg)&(~skin)&(lum<185)&(r+5>=b)
print('cand', int(cand.sum()))

def flood(seed, mask, box):
    x0,y0,x1,y1=box
    vis=np.zeros(mask.shape, bool)
    q=deque([seed])
    vis[seed[1], seed[0]]=True
    while q:
        x,y=q.popleft()
        for dx in (-1,0,1):
            for dy in (-1,0,1):
                if dx==0 and dy==0: continue
                nx,ny=x+dx,y+dy
                if nx<x0 or nx>=x1 or ny<y0 or ny>=y1: continue
                if vis[ny,nx] or not mask[ny,nx]: continue
                vis[ny,nx]=True
                q.append((nx,ny))
    return vis

near=flood((345,148), cand, (312,132,390,190))
far=flood((415,155), cand, (388,136,445,200))
print('near', int(near.sum()), 'far', int(far.sum()))

def showmask(mask, box, path, scale=8):
    x0,y0,x1,y1=box
    h,w=y1-y0,x1-x0
    canvas=np.full((h, w*2+4, 3), 240, np.uint8)
    canvas[:,:w]=src[y0:y1,x0:x1].astype(np.uint8)
    m=np.full((h,w,3),240,np.uint8)
    m[mask[y0:y1,x0:x1]]=(70,42,24)
    # overlay v6 alpha edge in green
    aa=v6[y0:y1,x0:x1,3]>20
    canvas[:,w+4:]=m
    Image.fromarray(canvas).resize((canvas.shape[1]*scale, canvas.shape[0]*scale), Image.NEAREST).save(path)

showmask(near, (314,136,372,172), base+'collar_pants_fix/_work/view/flood_near.png')
showmask(far, (388,136,444,180), base+'collar_pants_fix/_work/view/flood_far.png')

print('NEAR flood vs v6 leftmost')
for y in range(142,162):
    xs=np.where(near[y])[0]
    xs=xs[(xs>=310)&(xs<380)]
    vx=np.where(v6[y,:,3]>20)[0]
    vx=vx[(vx>=310)&(vx<380)]
    print(y, 'flood', (int(xs.min()), int(xs.max()), len(xs)) if len(xs) else None, 'v6', (int(vx.min()), int(vx.max())) if len(vx) else None)

print('FAR flood vs v6')
for y in range(140,172):
    xs=np.where(far[y])[0]
    xs=xs[(xs>=385)&(xs<450)]
    vx=np.where(v6[y,:,3]>20)[0]
    vx=vx[(vx>=385)&(vx<450)]
    print(y, 'flood', (int(xs.min()), int(xs.max())) if len(xs) else None, 'v6', (int(vx.min()), int(vx.max())) if len(vx) else None)
