
import shutil, numpy as np, cv2
from PIL import Image
PARTS='/workspace/paperdoll_1228/leather_parts_1230/from_generated/parts/'
BODY='/workspace/paperdoll_1228/self_rig_inplace_run/v23/parts/'
shutil.copy2(PARTS+'leather_trousers_shin_imgR.png', '/workspace/paperdoll_1228/leather_parts_1230/from_generated/_work/shinR_before_shift.png')
shutil.copy2(PARTS+'leather_boot_foot_imgR.png', '/workspace/paperdoll_1228/leather_parts_1230/from_generated/_work/bootR_before_rebuild.png')
L=np.array(Image.open(PARTS+'leather_trousers_shin_imgR.png').convert('RGBA'))
B=np.array(Image.open(BODY+'shin_imgR_arc.png').convert('RGBA'))
body=B[:,:,3]>20
ys,xs=np.where(body)
cx=float(xs.mean())
sx=1.08; dx=-12
M=np.float32([[sx,0,cx-sx*cx+dx],[0,1,0]])
S=cv2.warpAffine(L, M, (768,768), flags=cv2.INTER_LINEAR, borderValue=(0,0,0,0))
Image.fromarray(S).save(PARTS+'leather_trousers_shin_imgR.png')
la=S[:,:,3]>18
print('shin unc', int((body&~la).sum()), 'out', int((la&~body).sum()))
# install rebuilt far boot
boot=Image.open('/workspace/paperdoll_1228/leather_parts_1230/from_generated/_work/farboot_fg_rebuild.png').convert('RGBA')
boot.save(PARTS+'leather_boot_foot_imgR.png')
print('boot installed')

def prev(path, outp):
    A=np.array(Image.open(path).convert('RGBA'))
    ys,xs=np.where(A[:,:,3]>8)
    crop=A[ys.min()-6:ys.max()+6, xs.min()-6:xs.max()+6]
    bg=np.zeros(crop.shape[:2]+(3,),np.uint8); bg[:]=(255,0,255)
    al=crop[:,:,3:4]/255.0
    out=(crop[:,:,:3]*al+bg*(1-al)).astype(np.uint8)
    Image.fromarray(out).resize((out.shape[1]*2,out.shape[0]*2), Image.NEAREST).save(outp)
prev(PARTS+'leather_trousers_shin_imgR.png', '/workspace/paperdoll_1228/leather_parts_1230/from_generated/_work/shinR_shifted.png')
