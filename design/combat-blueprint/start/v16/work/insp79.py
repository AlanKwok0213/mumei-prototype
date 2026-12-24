
from PIL import Image
import numpy as np
R='/workspace/mumei-combat-blueprint/start/'
def load(p): return np.asarray(Image.open(p).convert('RGBA')).astype(int)
jobs={'european':('comp13_european.png',[(190,'L'),(200,'L')]),'chinese':('comp9_chinese.png',[(170,'R'),(210,'R')]),'japanese':('comp11_japanese.png',[(200,'L')])}
for k,(cur,scans) in jobs.items():
    c=load(cur)
    v=load(R+f'v15/chars/char_v15_{k}.png'); vp=np.zeros_like(c); vp[40:]=v
    w=np.load(f'p6_wa_{k}.npy').astype(int)
    op=np.load(f'p6_open_{k}.npy')
    for y,side in scans:
        xs=np.where(op[y])[0]
        if len(xs)==0: continue
        if side=='L': rng=range(xs.min()-12,xs.min()+14)
        else: rng=range(xs.max()-14,xs.max()+12)
        print(k,y,side,'open',xs.min(),xs.max())
        for x in rng:
            print('   ',x,'cur',c[y,x],'v15',vp[y,x],'wa',w[y,x])
