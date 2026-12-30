import sys
sys.path.insert(0,'_work')
import assemble as A
from PIL import Image
P,L=A.load()
L=dict(L)
L['ljer']=Image.open('collar_fix/parts/leather_jerkin_torso_collar.png').convert('RGBA')
L['lpel']=Image.new('RGBA',(768,768),(0,0,0,0))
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
    im.crop((250,250,560,520)).resize((620,540)).save(f'collar_pants_fix/_work/nopel_{i:02d}.png')
print('ok')
