
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/collar_pants_fix/_work/'
rows=[]
for i,dx in [(0,27),(4,31),(8,27),(12,24)]:
    im=np.array(Image.open(base+f'view/smf_{i:02d}.png').convert('RGB'))
    old=np.array(Image.open(base+f'hkf_{i:02d}.png').convert('RGB'))
    # shift left by dx to align? earlier shift[:, :-27]=f0[:,27:] aligned frame 0
    def sh(a,dx):
        out=np.full_like(a,242)
        out[:, :-dx]=a[:, dx:]
        return out
    a=sh(old,dx); b=sh(im,dx)
    rows.append(np.concatenate([a[120:330,300:460], np.full((210,3,3),0,np.uint8), b[120:330,300:460]],1))
gap=np.full((6, rows[0].shape[1],3),40,np.uint8)
out=rows[0]
for r in rows[1:]:
    out=np.concatenate([out,gap,r],0)
Image.fromarray(out).resize((out.shape[1]*2,out.shape[0]*2), Image.NEAREST).save(base+'view/smzoom.png')
print(out.shape)
