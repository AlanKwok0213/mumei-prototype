
import sys, os
import numpy as np
from PIL import Image
sys.path.insert(0, "/workspace/paperdoll_1228/leather_parts_1230/from_generated/_work")
import assemble as A

P, L = A.load()
for i in (4, 12):
    body = dict(A.rig.posed(P, i))
    leath = A.posed_leather(P, L, i)
    for name, im in [("foR", body["foR"]), ("lfoR", leath["lfoR"]), ("lshR", leath["lshR"])]:
        arr = np.array(im.convert("RGBA"))
        a = arr[:,:,3]
        ys, xs = np.where(a>10)
        crop = arr[ys.min()-4:ys.max()+5, xs.min()-4:xs.max()+5]
        bg = np.zeros(crop.shape[:2]+(3,), np.uint8); bg[:]=(255,0,255)
        al = crop[:,:,3:4]/255.0
        out = (crop[:,:,:3]*al + bg*(1-al)).astype(np.uint8)
        Image.fromarray(out).resize((out.shape[1]*2, out.shape[0]*2), Image.NEAREST).save(f"/workspace/paperdoll_1228/leather_parts_1230/from_generated/_work/posed{i}_{name}.png")
        print(i, name, crop.shape, "alpha min nonzero", int(a[a>0].min()), "partial", int(((a>0)&(a<250)).sum()))
