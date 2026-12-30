import sys
sys.path.insert(0,'_work')
import assemble as A
from PIL import Image
import numpy as np

P,L=A.load()
L0=dict(L)
Ln=dict(L); Ln['lpel']=Image.new('RGBA',(768,768),(0,0,0,0))

def render(L,i):
    body=dict(A.rig.posed(P,i))
    le=A.posed_leather(P,L,i)
    layers=[(n, le[n] if n in le else body[n]) for n in A.ORDER]
    im,c=A.rig.layers.composite(layers,bg=(242,242,242,255))
    return np.array(im.convert('RGB'))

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
    X=np.hstack([src_pts, np.ones((3,1))])
    return np.linalg.solve(X, dst).T

viscount=np.zeros((768,768), np.uint16)
for i in range(16):
    a=render(L0,i).astype(int)
    b=render(Ln,i).astype(int)
    diff=np.abs(a-b).sum(axis=2)>18
    M=affine(i)
    ys,xs=np.mgrid[260:430,300:480]
    rest=np.stack([xs.ravel(), ys.ravel(), np.ones(xs.size)],0)
    dst=M@rest
    dx=np.rint(dst[0]).astype(int); dy=np.rint(dst[1]).astype(int)
    valid=(dx>=0)&(dx<768)&(dy>=0)&(dy<768)
    hit=np.zeros(xs.size,bool)
    hit[valid]=diff[dy[valid], dx[valid]]
    viscount[ys.ravel()[hit], xs.ravel()[hit]] += 1
    print(i, int(diff.sum()))

pel=np.array(Image.open('parts/leather_trousers_pelvis_briefs.png').convert('RGBA'))
vis=pel[:,:,:3].copy()
m=viscount>0
vis[m]=(np.array([255,40,40])*0.65 + vis[m]*0.35).astype(np.uint8)
Image.fromarray(vis).crop((310,270,470,400)).resize((480,390), Image.NEAREST).save('collar_pants_fix/_work/pel_visible.png')
np.save('collar_pants_fix/_work/pel_viscount.npy', viscount)
print('visible rest', int(m.sum()), 'pel alpha', int((pel[:,:,3]>20).sum()))
