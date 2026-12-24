
from PIL import Image
import numpy as np, cv2
def load(p): return np.asarray(Image.open(p).convert('RGBA')).astype(np.float32)
for k,src in [('japanese','comp6'),('european','comp7'),('chinese','comp7')]:
    c=load(f'{src}_{k}.png'); H,W=c.shape[:2]
    head=c[:int(0.3*H)]
    A=head[...,3]
    print(k,'alpha hist head', np.histogram(A,bins=[0,1,50,100,150,200,230,250,256])[0].tolist())
    rgb=head[...,:3]
    mag=((rgb[...,0]+rgb[...,2])/2-rgb[...,1]>15)
    print('  magenta px', int(mag.sum()), 'of which alpha<250', int((mag&(A<250)).sum()), 'alpha==255', int((mag&(A>=250)).sum()))
    # magenta opaque
    ys,xs=np.where(mag&(A>=250))
    if len(ys): print('  opaque magenta sample', [(int(ys[i]),int(xs[i]),head[ys[i],xs[i]].tolist()) for i in np.linspace(0,len(ys)-1,8).astype(int)])
