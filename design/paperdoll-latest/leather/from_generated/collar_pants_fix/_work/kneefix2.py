import numpy as np, cv2
from PIL import Image

def shift_extend_bottom(leather, body, extra=24):
    out=leather.copy()
    H,W=out.shape[:2]
    bd=cv2.dilate((body[...,3]>20).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9)))>0
    # shift leather down by extra and use it to fill below, keeping original on top
    shifted=np.zeros_like(out)
    shifted[extra:]=leather[:-extra]
    # only add where shifted is opaque and inside body corridor, and below original coverage? 
    add=(shifted[...,3]>40)&bd&(out[...,3]<40)
    out[add]=shifted[add]
    out[add,3]=255
    return out

def shift_extend_top(leather, body, extra=20):
    out=leather.copy()
    H,W=out.shape[:2]
    bd=cv2.dilate((body[...,3]>20).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9)))>0
    shifted=np.zeros_like(out)
    shifted[:-extra]=leather[extra:]
    add=(shifted[...,3]>40)&bd&(out[...,3]<40)
    out[add]=shifted[add]
    out[add,3]=255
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

def union(a,b):
    o=a.copy(); o[...,3]=np.maximum(a[...,3],b[...,3]); return o
nthL=shift_extend_bottom(thL, union(bthL,bshL), 28)
nthR=shift_extend_bottom(thR, union(bthR,bshR), 28)
nshL=shift_extend_top(shL, union(bthL,bshL), 22)
nshR=shift_extend_top(shR, union(bthR,bshR), 22)
for name,a in [('thL',nthL),('thR',nthR),('shL',nshL),('shR',nshR)]:
    Image.fromarray(a).save(f'collar_pants_fix/_work/{name}_ext2.png')

def flat(a):
    bg=np.zeros(a.shape[:2]+(3,),np.uint8); bg[:]=200
    al=a[...,3:4]/255.
    return Image.fromarray((a[...,:3]*al+bg*(1-al)).astype(np.uint8))
sheet=Image.new('RGB',(200*4,420),(200,200,200))
for i,a in enumerate([nthL,nthR,nshL,nshR]):
    c=flat(a).crop((300,300,480,700)).resize((200,420))
    sheet.paste(c,(i*200,0))
sheet.save('collar_pants_fix/_work/knee_ext2_parts.png')
print('ok')
