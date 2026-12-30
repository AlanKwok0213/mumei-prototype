import numpy as np
from PIL import Image
for i in (0,4,8,12):
    im=np.array(Image.open(f'frames/frame_{i:02d}.png').convert('RGB')).astype(int)
    lum=im.mean(2)
    # pale pixels inside leg region that are lighter than leather and not background
    bg=(np.abs(im-242).sum(2)<18)
    pale=(lum>150)&(lum<225)&~bg
    ys,xs=np.where(pale & (np.arange(768)[:,None]>300))
    print(i,'pale',len(xs))
    if len(xs):
        # cluster roughly by y bands
        for y0 in range(300,760,40):
            m=(ys>=y0)&(ys<y0+40)
            if m.sum()>3:
                print('  y',y0,int(m.sum()),'x',xs[m].min(),xs[m].max(), 'mean rgb', im[ys[m],xs[m]].mean(0).round(1))
