
from PIL import Image
import numpy as np, cv2
def defringe2(src,dst,band=3,thr=12):
    a=np.asarray(Image.open(src).convert('RGBA')).astype(np.float32)
    rgb=a[...,:3].copy(); A=a[...,3].copy()
    fg=A>8
    dist=cv2.distanceTransform(fg.astype(np.uint8), cv2.DIST_L2, 5)
    mag=(rgb[...,0]+rgb[...,2])/2-rgb[...,1]
    interior=(A>=250)&(dist>band)&(mag<thr)
    edge=fg&(dist<=band+0.5)
    need=fg & ~interior & ((mag>=thr) | ((A<250)&edge))
    inv=(~interior).astype(np.uint8)
    d,lbl=cv2.distanceTransformWithLabels(inv, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    ys,xs=np.where(interior)
    lut=np.zeros((lbl.max()+1,2),np.int32)
    lut[lbl[interior],0]=ys; lut[lbl[interior],1]=xs
    ny=lut[lbl,...,0]; nx=lut[lbl,...,1]
    newrgb=rgb.copy(); newrgb[need]=rgb[ny[need],nx[need]]
    A2=A.copy(); A2[A2<12]=0
    out=np.dstack([newrgb,A2]).clip(0,255).astype(np.uint8)
    Image.fromarray(out,'RGBA').save(dst)
    return int(need.sum())
