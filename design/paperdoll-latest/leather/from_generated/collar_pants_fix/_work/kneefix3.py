import numpy as np, cv2
from PIL import Image

def load(p):
    return np.array(Image.open(p).convert('RGBA'))

B='/workspace/paperdoll_1228/self_rig_inplace_run/v23/parts/'

def extend_bottom(leather, body, ref_y, end_y):
    out=leather.copy()
    H,W=out.shape[:2]
    bd=cv2.dilate((body[...,3]>20).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7)))>0
    xs=np.where(leather[ref_y,:,3]>40)[0]
    left,right=int(xs.min()), int(xs.max())
    # bottom of existing per column
    for y in range(ref_y, end_y+1):
        # slight taper toward end, but keep most width
        t=(y-ref_y)/max(1,end_y-ref_y)
        l=int(round(left + 1*t))
        r=int(round(right - 1*t))
        for x in range(l, r+1):
            if not bd[y,x]:
                continue
            if out[y,x,3]>40:
                continue
            # sample texture from ref band
            sy=ref_y - ((y-ref_y) % 18)
            sx=x
            if leather[sy,sx,3]<40:
                # search nearby
                found=False
                for dx in range(0,12):
                    for sxx in (sx-dx, sx+dx):
                        if 0<=sxx<W and leather[sy,sxx,3]>40:
                            sx=sxx; found=True; break
                    if found: break
                if not found:
                    continue
            out[y,x,:3]=leather[sy,sx,:3]
            out[y,x,3]=255
    return out

def extend_top(leather, body, ref_y, end_y):
    out=leather.copy()
    H,W=out.shape[:2]
    bd=cv2.dilate((body[...,3]>20).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7)))>0
    xs=np.where(leather[ref_y,:,3]>40)[0]
    left,right=int(xs.min()), int(xs.max())
    for y in range(end_y, ref_y+1):
        t=(ref_y-y)/max(1,ref_y-end_y)
        l=int(round(left + 1*t))
        r=int(round(right - 1*t))
        for x in range(l, r+1):
            if not bd[y,x]:
                continue
            if out[y,x,3]>40:
                continue
            sy=ref_y + ((ref_y-y) % 18)
            sx=x
            if leather[sy,sx,3]<40:
                found=False
                for dx in range(0,12):
                    for sxx in (sx-dx, sx+dx):
                        if 0<=sxx<W and leather[sy,sxx,3]>40:
                            sx=sxx; found=True; break
                    if found: break
                if not found:
                    continue
            out[y,x,:3]=leather[sy,sx,:3]
            out[y,x,3]=255
    return out

thL=load('parts/leather_trousers_thigh_imgL.png')
thR=load('parts/leather_trousers_thigh_imgR.png')
shL=load('parts/leather_trousers_shin_imgL.png')
shR=load('parts/leather_trousers_shin_imgR.png')
bthL=load(B+'thigh_imgL_arc_inner.png')
bthR=load(B+'thigh_imgR_arc.png')
bshL=load(B+'shin_imgL_arc.png')
bshR=load(B+'shin_imgR_arc.png')

def union(a,b):
    o=np.zeros_like(a)
    o[...,3]=np.maximum(a[...,3], b[...,3])
    return o

nthL=extend_bottom(thL, union(bthL,bshL), 492, 548)
nthR=extend_bottom(thR, union(bthR,bshR), 492, 546)
nshL=extend_top(shL, union(bthL,bshL), 516, 455)
nshR=extend_top(shR, union(bthR,bshR), 516, 450)
for n,a in [('thL',nthL),('thR',nthR),('shL',nshL),('shR',nshR)]:
    Image.fromarray(a).save(f'collar_pants_fix/_work/{n}_ext3.png')
    ys,xs=np.where(a[...,3]>20)
    print(n, int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max()))

def flat(a):
    bg=np.zeros(a.shape[:2]+(3,),np.uint8); bg[:]=210
    al=a[...,3:4]/255.
    return Image.fromarray((a[...,:3]*al+bg*(1-al)).astype(np.uint8))
sheet=Image.new('RGB',(190*4,430),(210,210,210))
for i,a in enumerate([nthL,nthR,nshL,nshR]):
    c=flat(a).crop((290,300,480,700)).resize((190,400))
    sheet.paste(c,(i*190,0))
sheet.save('collar_pants_fix/_work/knee_ext3_parts.png')
print('ok')
