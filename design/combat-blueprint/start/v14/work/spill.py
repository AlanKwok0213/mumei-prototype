from PIL import Image
import numpy as np
for k in ['jp','eu','cn']:
    a=np.asarray(Image.open(f'{k}_cut.png').convert('RGBA')).astype(int)
    r,g,b,al=a[...,0],a[...,1],a[...,2],a[...,3]
    gr=g-np.maximum(r,b)
    fg=al>0
    edge=fg & (al<250)
    print(k,'fg',fg.sum(),'greenish>10',(fg&(gr>10)).sum(),'greenish>25',(fg&(gr>25)).sum(), 'edge green>10', (edge&(gr>10)).sum(), 'opaque green>10',(fg&(al>=250)&(gr>10)).sum())
for k,f in [('jp','jp_ab2_cut'),('eu','eu_ab1_cut'),('cn','cn_ab2_cut')]:
    a=np.asarray(Image.open(f'../../v13/work/{f}.png').convert('RGBA')).astype(int)
    r,g,b,al=a[...,0],a[...,1],a[...,2],a[...,3]
    gr=g-np.maximum(r,b); fg=al>0
    print('v13',k,'greenish>10',(fg&(gr>10)).sum(),'greenish>25',(fg&(gr>25)).sum())
