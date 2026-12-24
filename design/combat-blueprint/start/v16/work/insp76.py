
from PIL import Image
import numpy as np
R='/workspace/mumei-combat-blueprint/start/'
def load(p): return np.asarray(Image.open(p).convert('RGBA')).astype(int)
for k,cur in [('european','comp13_european.png'),('chinese','comp9_chinese.png'),('japanese','comp11_japanese.png')]:
    c=load(cur); w=np.load(f'p6_wa_{k}.npy').astype(int)
    v=load(R+f'v15/chars/char_v15_{k}.png'); vp=np.zeros_like(c); vp[40:]=v
    op=np.load(f'p6_open_{k}.npy')
    for nm,a in [('cur',c),('wa',w),('v15',vp)]:
        r,g,b,al=a[...,0],a[...,1],a[...,2],a[...,3]
        pur=(r>g+25)&(b>g+25)&(al>0)
        ys,xs=np.where(pur)
        print(k,nm,'purple',pur.sum(),'semi',((al>0)&(al<250)).sum(), 'shape',a.shape)
        if pur.sum(): print('   bbox',xs.min(),xs.max(),ys.min(),ys.max(), 'semi among', ((al[pur]<250)).sum())
    print(k,'open dtype',op.dtype,op.shape,op.min(),op.max(), (op>0).sum())
