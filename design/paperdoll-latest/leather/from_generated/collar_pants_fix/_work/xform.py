import sys
sys.path.insert(0,'_work')
import assemble as A
from PIL import Image
import numpy as np

P,L=A.load()

def markers():
    im=Image.new('RGBA',(768,768),(0,0,0,0))
    a=np.array(im)
    pts={'r':(360,340,(255,0,0,255)),'g':(430,340,(0,255,0,255)),'b':(390,400,(0,0,255,255))}
    for name,(x,y,c) in pts.items():
        a[y-1:y+2,x-1:x+2]=c
    return Image.fromarray(a), pts

def find(im, color):
    a=np.array(im.convert('RGBA'))
    m=(a[:,:,0]==color[0])&(a[:,:,1]==color[1])&(a[:,:,2]==color[2])&(a[:,:,3]>200)
    ys,xs=np.where(m)
    if len(xs)==0:
        # tolerate
        d=np.abs(a[:,:,:3].astype(int)-np.array(color[:3])).sum(axis=2)
        m=(d<30)&(a[:,:,3]>100)
        ys,xs=np.where(m)
    if len(xs)==0:
        return None
    return float(xs.mean()), float(ys.mean())

mk, pts = markers()
for key in ['briefs','thL','thR','shL','shR']:
    print('KEY', key)
    for i in range(16):
        Q=dict(P)
        Q[key]=mk
        named=dict(A.rig.posed(Q,i))
        im=named[key]
        locs={n:find(im,c) for n,(x,y,c) in pts.items()}
        print(i, locs)
