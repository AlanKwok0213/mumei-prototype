import sys
sys.path.insert(0,'_work')
import assemble as A
from PIL import Image
import numpy as np

P,L=A.load()
L=dict(L)
L['lpel']=Image.new('RGBA',(768,768),(0,0,0,0))

src_pts=np.array([[360,340],[430,340],[390,400]],dtype=float)

def markers():
    a=np.zeros((768,768,4),np.uint8)
    cols=[(255,0,0,255),(0,255,0,255),(0,0,255,255)]
    for (x,y),c in zip(src_pts.astype(int), cols):
        a[y-1:y+2,x-1:x+2]=c
    return Image.fromarray(a)

def find(im, color):
    a=np.array(im.convert('RGBA'))
    d=np.abs(a[:,:,:3].astype(int)-np.array(color)).sum(axis=2)
    m=(d<40)&(a[:,:,3]>80)
    ys,xs=np.where(m)
    return float(xs.mean()), float(ys.mean())

mk=markers()
def affine(i):
    Q=dict(P); Q['briefs']=mk
    im=dict(A.rig.posed(Q,i))['briefs']
    dst=np.array([find(im,(255,0,0)), find(im,(0,255,0)), find(im,(0,0,255))], float)
    # solve dst = M * [x,y,1]
    X=np.hstack([src_pts, np.ones((3,1))])
    M=np.linalg.solve(X, dst).T  # 2x3
    return M

def invert(M):
    A2=np.eye(3); A2[:2]=M
    return np.linalg.inv(A2)

need=np.zeros((768,768), np.uint16)
outside=np.zeros((768,768), np.uint16)
onleather=np.zeros((768,768), np.uint16)

for i in range(16):
    M=affine(i)
    inv=invert(M)
    body=dict(A.rig.posed(P,i))
    le=A.posed_leather(P,L,i)
    layers=[(n, le[n] if n in le else body[n]) for n in A.ORDER]
    im,c=A.rig.layers.composite(layers,bg=(242,242,242,255))
    arr=np.array(im.convert('RGB')).astype(int)
    # black underwear
    black=(arr[:,:,0]<45)&(arr[:,:,1]<45)&(arr[:,:,2]<50)
    bg=(np.abs(arr[:,:,0]-242)<8)&(np.abs(arr[:,:,1]-242)<8)&(np.abs(arr[:,:,2]-242)<8)
    # sample rest grid
    ys,xs=np.mgrid[270:430, 310:470]
    rest=np.stack([xs.ravel(), ys.ravel(), np.ones(xs.size)], axis=0)
    dst=M @ rest
    dx=np.rint(dst[0]).astype(int); dy=np.rint(dst[1]).astype(int)
    valid=(dx>=0)&(dx<768)&(dy>=0)&(dy<768)
    hit_black=np.zeros(xs.size, bool)
    hit_bg=np.zeros(xs.size, bool)
    hit_black[valid]=black[dy[valid], dx[valid]]
    hit_bg[valid]=bg[dy[valid], dx[valid]]
    rr=ys.ravel(); cc=xs.ravel()
    need[rr[hit_black], cc[hit_black]] += 1
    outside[rr[hit_bg], cc[hit_bg]] += 1
    print(i, 'black', int(hit_black.sum()), 'bg', int(hit_bg.sum()), 'M', np.round(M,3).tolist())

# visualize
vis=np.zeros((768,768,3), np.uint8)
vis[:]=235
vis[need>0]=(180,40,40)
vis[outside>0]=(40,40,180)
vis[(need>0)&(outside>0)]=(180,40,180)
Image.fromarray(vis).crop((310,270,470,430)).resize((480,480), Image.NEAREST).save('collar_pants_fix/_work/pel_need.png')
np.save('collar_pants_fix/_work/pel_need.npy', need)
np.save('collar_pants_fix/_work/pel_out.npy', outside)
print('need px', int((need>0).sum()), 'outside', int((outside>0).sum()), 'both', int(((need>0)&(outside>0)).sum()))
