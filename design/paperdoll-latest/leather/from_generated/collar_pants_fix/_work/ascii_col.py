
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
m=np.load(base+'collar_pants_fix/_work/leather_mask.npy')
hk=np.array(Image.open(base+'collar_pants_fix/_work/jerkin_hk.png').convert('RGBA'))
src=np.array(Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB'))
lines=[]
lines.append('NEAR collar y, source mask x-range, jerkin alpha>20 x-range, jerkin alpha>128')
for y in range(136, 200):
    sm=np.where(m[y, 310:390])[0]+310
    ja=np.where(hk[y, 310:390, 3]>20)[0]+310
    jb=np.where(hk[y, 310:390, 3]>128)[0]+310
    def rng(xs):
        if len(xs)==0: return '-'
        # segments
        segs=[]
        s=xs[0]; p=xs[0]
        for x in xs[1:]:
            if x>p+1:
                segs.append(f'{s}-{p}')
                s=x
            p=x
        segs.append(f'{s}-{p}')
        return ','.join(segs)
    lines.append(f'y{y} src {rng(sm)} | j20 {rng(ja)} | j128 {rng(jb)}')
lines.append('')
lines.append('FAR collar')
for y in range(136, 200):
    sm=np.where(m[y, 390:460])[0]+390
    ja=np.where(hk[y, 390:460, 3]>20)[0]+390
    def rng(xs):
        if len(xs)==0: return '-'
        segs=[]; s=xs[0]; p=xs[0]
        for x in xs[1:]:
            if x>p+1:
                segs.append(f'{s}-{p}'); s=x
            p=x
        segs.append(f'{s}-{p}')
        return ','.join(segs)
    lines.append(f'y{y} src {rng(sm)} | j20 {rng(ja)}')
open(base+'collar_pants_fix/_work/view/ascii_col.txt','w').write('\n'.join(lines))
