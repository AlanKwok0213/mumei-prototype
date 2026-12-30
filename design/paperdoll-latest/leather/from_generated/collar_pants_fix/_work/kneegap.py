
import os, sys
os.chdir('/workspace/paperdoll_1228/leather_parts_1230/from_generated')
sys.path.insert(0,'_work')
import assemble as A
import numpy as np
from PIL import Image
from scipy import ndimage

ORDER_NEW = [
    "uaR","faR","lbrR","haR",
    "briefs","lpel",
    "thR","lthR",
    "shR","lshR",
    "foR","lfoR",
    "torso","ljer",
    "neck","head",
    "shL","lshL",
    "foL","lfoL",
    "thL","lthL",
    "uaL","faL","lbrL","haL",
]
P,L=A.load()

def al(im):
    return np.array(im.convert('RGBA'))[...,3]

for i in range(16):
    le=A.posed_leather(P,L,i)
    body=dict(A.rig.posed(P,i))
    thL=al(le['lthL'])>20
    shL=al(le['lshL'])>20
    thR=al(le['lthR'])>20
    shR=al(le['lshR'])>20
    foL=al(le['lfoL'])>20
    foR=al(le['lfoR'])>20
    # body skin legs
    bthL=al(body['thL'])>20
    bshL=al(body['shL'])>20
    bthR=al(body['thR'])>20
    bshR=al(body['shR'])>20
    # near knee gap: body leg visible? leather union of near thigh+shin+foot
    near_le=thL|shL|foL
    near_body=bthL|bshL
    # skin showing: body leg not covered by leather near
    skin=near_body & ~near_le
    # also gap between thigh and shin leather: dilate both and see background between
    # pixels close to both thigh and shin but not leather
    dt=ndimage.distance_transform_edt(~thL)
    ds=ndimage.distance_transform_edt(~shL)
    gapL=(dt<=6)&(ds<=6)&(~thL)&(~shL)&(~foL)
    dt=ndimage.distance_transform_edt(~thR)
    ds=ndimage.distance_transform_edt(~shR)
    gapR=(dt<=6)&(ds<=6)&(~thR)&(~shR)&(~foR)
    print(f'f{i:02d} near skin {int(skin.sum())} near gap {int(gapL.sum())} far gap {int(gapR.sum())} far skin {int(((bthR|bshR)&~(thR|shR|foR)).sum())}')
