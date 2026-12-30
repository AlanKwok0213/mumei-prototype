import numpy as np, cv2
from PIL import Image

def extend_bottom(leather, body, extra=22, inset=2):
    out=leather.copy()
    H,W=out.shape[:2]
    b=body[...,3]>20
    # dilate body so leather can cover edge
    k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7))
    bd=cv2.dilate(b.astype(np.uint8), k)>0
    for x in range(W):
        ys=np.where(out[:,x,3]>40)[0]
        if len(ys)<8: continue
        yb=ys.max()
        # source row inside the part, above rounded tip
        srcy=max(ys.min(), yb-6)
        if out[srcy,x,3]<40:
            continue
        color=out[srcy,x].copy()
        color[3]=255
        for y in range(yb+1, min(H, yb+1+extra)):
            if bd[y,x]:
                out[y,x]=color
    return out

def extend_top(leather, body, extra=18):
    out=leather.copy()
    H,W=out.shape[:2]
    b=body[...,3]>20
    k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7))
    bd=cv2.dilate(b.astype(np.uint8), k)>0
    # also allow extension into thigh body so overlap increases
    for x in range(W):
        ys=np.where(out[:,x,3]>40)[0]
        if len(ys)<8: continue
        yt=ys.min()
        srcy=min(ys.max(), yt+6)
        color=out[srcy,x].copy(); color[3]=255
        for y in range(max(0, yt-extra), yt):
            if bd[y,x] or True:
                # only if within horizontal span of shin at top, checked by bd or nearby
                if bd[y,x]:
                    out[y,x]=color
    return out

B='/workspace/paperdoll_1228/self_rig_inplace_run/v23/parts/'
thL=np.array(Image.open('parts/leather_trousers_thigh_imgL.png').convert('RGBA'))
thR=np.array(Image.open('parts/leather_trousers_thigh_imgR.png').convert('RGBA'))
shL=np.array(Image.open('parts/leather_trousers_shin_imgL.png').convert('RGBA'))
shR=np.array(Image.open('parts/leather_trousers_shin_imgR.png').convert('RGBA'))
bthL=np.array(Image.open(B+'thigh_imgL_arc_inner.png').convert('RGBA'))
bthR=np.array(Image.open(B+'thigh_imgR_arc.png').convert('RGBA'))
bshL=np.array(Image.open(B+'shin_imgL_arc.png').convert('RGBA'))
bshR=np.array(Image.open(B+'shin_imgR_arc.png').convert('RGBA'))
# union body thigh and shin for extension corridor
def union(a,b):
    o=a.copy()
    o[...,3]=np.maximum(a[...,3], b[...,3])
    return o
nthL=extend_bottom(thL, union(bthL,bshL), 26)
nthR=extend_bottom(thR, union(bthR,bshR), 26)
nshL=extend_top(shL, union(bthL,bshL), 20)
nshR=extend_top(shR, union(bthR,bshR), 20)
Image.fromarray(nthL).save('collar_pants_fix/_work/thL_ext.png')
Image.fromarray(nthR).save('collar_pants_fix/_work/thR_ext.png')
Image.fromarray(nshL).save('collar_pants_fix/_work/shL_ext.png')
Image.fromarray(nshR).save('collar_pants_fix/_work/shR_ext.png')

def flat(a):
    bg=np.zeros(a.shape[:2]+(3,),np.uint8); bg[:]=200
    al=a[...,3:4]/255.
    return Image.fromarray((a[...,:3]*al+bg*(1-al)).astype(np.uint8))
sheet=Image.new('RGB',(180*4,260),(200,200,200))
for i,a in enumerate([nthL,nthR,nshL,nshR]):
    im=flat(a)
    box=im.getbbox()
    c=im.crop((300,300,480,700)).resize((180,400))
    sheet.paste(c.resize((180,260)), (i*180,0))
sheet.save('collar_pants_fix/_work/knee_ext_parts.png')
print('ok')
