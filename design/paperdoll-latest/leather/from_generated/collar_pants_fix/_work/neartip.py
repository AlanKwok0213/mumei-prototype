
import numpy as np
from PIL import Image
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
src=Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGBA')
v5=Image.open(base+'collar_pants_fix/_work/jerkin_collar_v5.png').convert('RGBA')
bg=Image.new('RGBA', v5.size, (240,240,240,255))
a=bg.copy(); a.alpha_composite(src)
b=bg.copy(); b.alpha_composite(v5)
sheet=Image.new('RGB',(840,360),(240,240,240))
sheet.paste(a.convert('RGB').crop((312,132,370,180)).resize((406,336), Image.NEAREST),(4,10))
sheet.paste(b.convert('RGB').crop((312,132,370,180)).resize((406,336), Image.NEAREST),(420,10))
sheet.save(base+'collar_pants_fix/_work/view/near_tip_cmp.png')

# alpha profile of near tip
va=np.array(v5)[...,3]>20
print('v5 near tip rows')
for y in range(136,175):
    xs=np.where(va[y, 312:380])[0]
    if len(xs):
        print(y, int(xs.min()+312), int(xs.max()+312), len(xs))

# boots bottom
for i in (0,4,8,12):
    im=np.array(Image.open(base+f'collar_pants_fix/_work/ord_new_{i:02d}.png').convert('RGB'))
    # non-bg
    bgm=np.abs(im.astype(int)-242).sum(2)<18
    rows=np.where(~bgm)[0]
    print('frame', i, 'lowest content y', int(rows.max()), 'opaque-ish on y767', int((~bgm[767]).sum()), 'y766', int((~bgm[766]).sum()))
