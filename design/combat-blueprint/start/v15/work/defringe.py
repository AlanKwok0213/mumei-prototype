from PIL import Image
import numpy as np, cv2, sys

def defringe(src, dst, band=4, thr=12):
    a=np.asarray(Image.open(src).convert('RGBA')).astype(np.float32)
    rgb=a[...,:3].copy(); A=a[...,3].copy()
    H,W=A.shape
    fg=A>8
    # distance from outside
    dist=cv2.distanceTransform(fg.astype(np.uint8), cv2.DIST_L2, 5)
    mag=(rgb[...,0]+rgb[...,2])/2-rgb[...,1]
    # interior = opaque and away from edge and not magenta
    interior=(A>=250)&(dist>band)&(mag<thr)
    # everything else in fg gets colour from nearest interior
    need=fg & ~interior
    # nearest interior via distance transform with labels
    inv=(~interior).astype(np.uint8)
    d,lbl=cv2.distanceTransformWithLabels(inv, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
    # map label -> coordinate of interior pixel
    ys,xs=np.where(interior)
    # labels are assigned to zero pixels of inv? In OpenCV, labels index the zero pixels.
    # Build lookup: label value -> (y,x)
    lab_int=lbl[interior]
    lut=np.zeros((lbl.max()+1,2),np.int32)
    lut[lab_int,0]=ys; lut[lab_int,1]=xs
    ny=lut[lbl,...,0]; nx=lut[lbl,...,1]
    newrgb=rgb.copy()
    newrgb[need]=rgb[ny[need],nx[need]]
    # alpha: tighten the soft fringe slightly? keep alpha but drop very faint halo
    A2=A.copy()
    # remove faint outer halo pixels that are mostly fringe
    A2[(A2<12)]=0
    out=np.dstack([newrgb,A2]).clip(0,255).astype(np.uint8)
    Image.fromarray(out,'RGBA').save(dst)

if __name__=='__main__':
    defringe(sys.argv[1], sys.argv[2])
