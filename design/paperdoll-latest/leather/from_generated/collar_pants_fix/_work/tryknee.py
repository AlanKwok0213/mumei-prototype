import sys
sys.path.insert(0,'_work')
import assemble as A
from PIL import Image, ImageDraw
import numpy as np

P,L=A.load()
L=dict(L)
L['ljer']=Image.open('collar_fix/parts/leather_jerkin_torso_collar.png').convert('RGBA')
pel=np.array(Image.open('collar_pants_fix/_work/pelvis_poly.png').convert('RGBA'))
pel[395:]=0
# wait alpha only
pel=np.array(Image.open('collar_pants_fix/_work/pelvis_poly.png').convert('RGBA'))
pel[395:,:,3]=0
L['lpel']=Image.fromarray(pel)
L['lthL']=Image.open('collar_pants_fix/_work/thL_ext2.png').convert('RGBA')
L['lthR']=Image.open('collar_pants_fix/_work/thR_ext2.png').convert('RGBA')
L['lshL']=Image.open('collar_pants_fix/_work/shL_ext2.png').convert('RGBA')
L['lshR']=Image.open('collar_pants_fix/_work/shR_ext2.png').convert('RGBA')
col=Image.open('collar_fix/parts/leather_jerkin_collar_over.png').convert('RGBA')

def render(i):
    body=dict(A.rig.posed(P,i))
    le=A.posed_leather(P,L,i)
    Q=dict(P); Q['torso']=col
    le['lcol']=dict(A.rig.posed(Q,i))['torso']
    layers=[]
    for n in list(A.ORDER)+['lcol']:
        layers.append((n, le[n] if n in le else body[n]))
    im,c=A.rig.layers.composite(layers,bg=(242,242,242,255))
    return im.convert('RGB')

tiles=[]
for i in range(16):
    im=render(i)
    im.save(f'collar_pants_fix/_work/tryknee_{i:02d}.png')
for i in (0,4,8,12):
    im=Image.open(f'collar_pants_fix/_work/tryknee_{i:02d}.png').convert('RGB')
    tiles.append(im)
sheet=Image.new('RGB',(384*4,384))
for k,i in enumerate((0,4,8,12)):
    sheet.paste(tiles[i].resize((384,384)), (k*384,0))
sheet.save('collar_pants_fix/_work/tryknee_sheet.png')
print('done')
