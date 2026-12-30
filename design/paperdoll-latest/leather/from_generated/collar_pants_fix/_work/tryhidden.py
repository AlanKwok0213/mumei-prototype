import sys
sys.path.insert(0,'_work')
import assemble as A
from PIL import Image

P,L=A.load()
L=dict(L)
L['ljer']=Image.open('collar_fix/parts/leather_jerkin_torso_collar.png').convert('RGBA')
# hidden extensions: near shin upward, far thigh downward
L['lshL']=Image.open('collar_pants_fix/_work/shL_ext3.png').convert('RGBA')
L['lthR']=Image.open('collar_pants_fix/_work/thR_ext3.png').convert('RGBA')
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

for i in (0,4,8,12):
    im=render(i)
    im.save(f'collar_pants_fix/_work/hid_{i:02d}.png')
    im.crop((180,380,640,760)).resize((690,570)).save(f'collar_pants_fix/_work/hidb_{i:02d}.png')
print('ok')
