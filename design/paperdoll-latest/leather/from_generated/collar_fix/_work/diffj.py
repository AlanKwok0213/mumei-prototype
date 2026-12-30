import numpy as np
from PIL import Image
j=np.array(Image.open('parts/leather_jerkin_torso.png').convert('RGBA'))
w=np.array(Image.open('collar_fix/_work/src_on_jerkin.png').convert('RGB'))
a=j[...,3]
bg=np.zeros_like(w); bg[:]=220
al=a[...,None]/255
part=(j[...,:3]*al+bg*(1-al)).astype(np.uint8)
d=np.abs(part.astype(int)-w.astype(int)).sum(2)
print('mean diff inside', d[a>200].mean(), 'outside near', )
heat=np.clip(d*2,0,255).astype(np.uint8)
Image.fromarray(heat).crop((310,120,460,230)).resize((450,330),Image.NEAREST).save('collar_fix/_work/jerkin_diff.png')
side=Image.new('RGB',(450*2,330))
side.paste(Image.fromarray(part).crop((310,120,460,230)).resize((450,330),Image.NEAREST),(0,0))
side.paste(Image.fromarray(w).crop((310,120,460,230)).resize((450,330),Image.NEAREST),(450,0))
side.save('collar_fix/_work/jerkin_side.png')
