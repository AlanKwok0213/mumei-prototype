from PIL import Image
import numpy as np
for k in ['jp','eu','cn']:
    c=Image.open(f'{k}_cut.png').convert('RGBA')
    a=np.asarray(c).astype(int)
    al=a[...,3]
    ys,xs=np.where(al>128)
    band=(ys>0.15*c.height)&(ys<0.3*c.height)
    x0=max(xs[band].min()-30,0); y0=int(0.15*c.height)
    bg=Image.new('RGBA',c.size,(255,0,255,255)); bg.alpha_composite(c)
    comp=np.asarray(bg.convert('RGB')).astype(int)
    gr=comp[...,1]-np.maximum(comp[...,0],comp[...,2])
    sub=gr[y0:y0+200,x0:x0+160]
    print(k,'x0',x0,'y0',y0,'greenish composited px', (sub>15).sum())
    yy,xx=np.where(sub>15)
    for i in range(0,len(yy),max(1,len(yy)//8)):
        Y,X=yy[i]+y0,xx[i]+x0
        print('  ',X,Y,'rgba',a[Y,X].tolist(),'comp',comp[Y,X].tolist())
