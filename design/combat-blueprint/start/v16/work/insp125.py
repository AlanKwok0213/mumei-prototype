
from PIL import Image
import numpy as np
R='/workspace/mumei-combat-blueprint/start'
def L(p): return np.asarray(Image.open(p).convert('RGB')).astype(int)
a=L(f'{R}/v15/05_appearance_v15.png'); b=L(f'{R}/v16/05_appearance_v16.png')
d=np.abs(a-b).sum(2)>12
ys,xs=np.nonzero(d); print('app diff bbox',xs.min(),xs.max(),ys.min(),ys.max())
# rows above 263 changed?
print('app changed rows <263:', d[:263].sum(), ' changed outside x 328:644 above 263:', d[:263,:328].sum()+d[:263,644:].sum())
# name plate bottom: find plate
crop=np.concatenate([a[180:300,360:620],b[180:300,360:620]],1)
Image.fromarray(np.repeat(np.repeat(crop,2,0),2,1).astype(np.uint8)).save('insp125_appgap.png')
a=L(f'{R}/v15/04_identity_v15.png'); b=L(f'{R}/v16/04_identity_v16.png')
d=np.abs(a-b).sum(2)>12
ys,xs=np.nonzero(d); print('id diff bbox',xs.min(),xs.max(),ys.min(),ys.max())
a=L(f'{R}/v15/02_load_game_v15.png'); b=L(f'{R}/v16/02_load_game_v16.png')
d=np.abs(a-b).sum(2)>12
ys,xs=np.nonzero(d); print('load diff bbox',xs.min(),xs.max(),ys.min(),ys.max())
