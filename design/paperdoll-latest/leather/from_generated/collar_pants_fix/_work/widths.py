import numpy as np
from PIL import Image
B='/workspace/paperdoll_1228/self_rig_inplace_run/v23/parts/'
items={
 'lthL':'parts/leather_trousers_thigh_imgL.png',
 'lthR':'parts/leather_trousers_thigh_imgR.png',
 'thL':B+'thigh_imgL_arc_inner.png',
 'thR':B+'thigh_imgR_arc.png',
 'lshL':'parts/leather_trousers_shin_imgL.png',
 'lshR':'parts/leather_trousers_shin_imgR.png',
 'shL':B+'shin_imgL_arc.png',
 'shR':B+'shin_imgR_arc.png',
}
arr={k:np.array(Image.open(v).convert('RGBA')) for k,v in items.items()}
for y in range(320,530,10):
    bits=[]
    for k in ['thL','lthL','thR','lthR']:
        xs=np.where(arr[k][y,:,3]>20)[0]
        bits.append(f'{k}:{xs.min() if len(xs) else "-"}-{xs.max() if len(xs) else "-"}')
    print(y, ' '.join(bits))
print('---shins---')
for y in range(470,690,10):
    bits=[]
    for k in ['shL','lshL','shR','lshR']:
        xs=np.where(arr[k][y,:,3]>20)[0]
        bits.append(f'{k}:{xs.min() if len(xs) else "-"}-{xs.max() if len(xs) else "-"}')
    print(y, ' '.join(bits))
