
import sys
import numpy as np
from PIL import Image
sys.path.insert(0, '/workspace/paperdoll_1228/leather_parts_1230/from_generated/_work')
import assemble as A

P, L = A.load()

def alpha(im):
    return np.array(im.convert('RGBA'))[:,:,3] > 20

for i in (0,4,8,12):
    body = dict(A.rig.posed(P, i))
    leath = A.posed_leather(P, L, i)
    # composite order index
    idx = {n:k for k,n in enumerate(A.ORDER)}
    print('FRAME', i)
    for lk,(bk,fn) in A.LEATHER.items():
        b = alpha(body[bk])
        # visible body pixels of this limb: not covered by later opaque body/leather? just raw coverage by its leather
        la = alpha(leath[lk])
        unc = b & ~la
        print(' ', lk, 'body', int(b.sum()), 'unc by own leather', int(unc.sum()))
    # skin visible: compare assembled vs leather presence
