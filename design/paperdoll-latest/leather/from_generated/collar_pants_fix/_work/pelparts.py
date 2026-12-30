from PIL import Image
import numpy as np
def flat(p):
    im=Image.open(p).convert('RGBA')
    bg=Image.new('RGBA', im.size,(210,210,210,255))
    return Image.alpha_composite(bg,im).convert('RGB')
for n,p in [('orig','parts/leather_trousers_pelvis_briefs.png'),('poly','collar_pants_fix/_work/pelvis_poly.png'),('briefs','/workspace/paperdoll_1228/self_rig_inplace_run/v23/parts/briefs.png')]:
    a=np.array(Image.open(p).convert('RGBA'))
    ys,xs=np.where(a[...,3]>20)
    print(n, int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max()))
    flat(p).crop((310,270,470,430)).resize((480,480), Image.Resampling.NEAREST).save(f'collar_pants_fix/_work/pp_{n}.png')
