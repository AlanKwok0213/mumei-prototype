
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB')).astype(int)
v5=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_collar_v5.png').convert('RGBA'))
trial=np.array(Image.open(base+'collar_fix/parts/leather_jerkin_torso_collar.png').convert('RGBA'))
orig=np.array(Image.open(base+'parts/leather_jerkin_torso.png').convert('RGBA'))
mask=np.load(base+'collar_pants_fix/_work/leather_mask.npy')
print('mask', mask.shape, mask.dtype, mask.min(), mask.max(), int(mask.sum()))

# visualize far collar masks
H,W=mask.shape[:2]
yy,xx=np.mgrid[0:H,0:W]
# crop far
def showmask(m, path):
    img=np.zeros((m.shape[0], m.shape[1], 3), np.uint8)
    img[m]= (80,50,30)
    img[~m]=(240,240,240)
    Image.fromarray(img).crop((390,128,458,200)).resize((408,432), Image.NEAREST).save(path)

showmask(mask.astype(bool), base+'collar_pants_fix/_work/view/mask_far.png')
showmask(v5[...,3]>20, base+'collar_pants_fix/_work/view/v5_far_mask.png')
showmask(trial[...,3]>20, base+'collar_pants_fix/_work/view/trial_far_mask.png')

# difference in far collar box
box=(slice(128,200), slice(390,458))
sm=mask.astype(bool)[box]
vm=v5[...,3]>20
tm=trial[...,3]>20
print('src leather in far box', int(sm.sum()), 'v5', int(vm[box].sum()), 'trial', int(tm[box].sum()))
print('src & not v5', int((sm & ~vm[box]).sum()), 'v5 & not src', int((vm[box] & ~sm).sum()))

# near box
nbox=(slice(128,190), slice(312,380))
print('near src', int(mask.astype(bool)[nbox].sum()), 'v5', int(vm[nbox].sum()), 'src not v5', int((mask.astype(bool)[nbox] & ~vm[nbox]).sum()), 'v5 not src', int((vm[nbox] & ~mask.astype(bool)[nbox]).sum()))

# pale fringe pixels on v5 right side
rgb=v5[...,:3].astype(int)
lum=rgb.mean(2)
pale=(v5[...,3]>20)&(lum>140)&(rgb[...,0]>140)
ys,xs=np.where(pale)
print('pale opaque', len(ys))
if len(ys):
    print('pale bbox', xs.min(), xs.max(), ys.min(), ys.max())
    # count by region
    print('pale right x>420', int(((xs>420)).sum()), 'pale collar y<200', int((ys<200).sum()))
