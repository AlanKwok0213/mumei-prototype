
from PIL import Image
import numpy as np
def comp(a,bg):
    a=a.astype(float); al=a[...,3:4]/255
    return (a[...,:3]*al+np.array(bg)*(1-al)).astype(np.uint8)
L=lambda p: np.asarray(Image.open(p).convert('RGBA'))
k='european'
w=np.load(f'p6_wa_{k}.npy')
ims=[L('comp16_european.png'),L('comp17_european.png'),L('comp17df_european.png'),w]
a=ims[0]
ys,xs=np.nonzero(a[...,3]>10); top=ys.min()
cols=np.nonzero((a[top:top+90,:,3]>10).any(0))[0]
sl=(slice(top-8,top+130), slice(cols.max()-70,cols.max()+12))
row=np.concatenate([comp(i[sl],(235,235,225)) for i in ims],1)
Image.fromarray(np.repeat(np.repeat(row,3,0),3,1)).save('insp117.png')
# japanese full top
k='japanese'
w=np.load(f'p6_wa_{k}.npy')
ims=[L('comp16_japanese.png'),L('comp17_japanese.png'),w]
a=ims[0]; ys,xs=np.nonzero(a[...,3]>10); top=ys.min()
cols=np.nonzero((a[top:top+90,:,3]>10).any(0))[0]
sl=(slice(top-8,top+115), slice(cols.min()-10,cols.max()+10))
row=np.concatenate([comp(i[sl],(235,235,225)) for i in ims],1)
Image.fromarray(np.repeat(np.repeat(row,2,0),2,1)).save('insp117j.png')
