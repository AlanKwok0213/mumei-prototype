from PIL import Image
import numpy as np
B='/workspace/paperdoll_1228/self_rig_inplace_run/v23/parts/'
files={
'thL':'parts/leather_trousers_thigh_imgL.png',
'thR':'parts/leather_trousers_thigh_imgR.png',
'shL':'parts/leather_trousers_shin_imgL.png',
'shR':'parts/leather_trousers_shin_imgR.png',
'bthL':B+'thigh_imgL_arc_inner.png',
'bthR':B+'thigh_imgR_arc.png',
'bshL':B+'shin_imgL_arc.png',
'bshR':B+'shin_imgR_arc.png',
}
for n,p in files.items():
    a=np.array(Image.open(p).convert('RGBA'))
    print('==',n)
    for y in range(300,700,8):
        xs=np.where(a[y,:,3]>20)[0]
        if len(xs):
            print(y, int(xs.min()), int(xs.max()), int(xs.max()-xs.min()+1))
