import sys
sys.path.insert(0,'_work')
import assemble as A
from PIL import Image
import numpy as np

th=np.array(Image.open('parts/leather_trousers_thigh_imgL.png').convert('RGBA'))
pel=np.array(Image.open('collar_pants_fix/_work/pelvis_poly.png').convert('RGBA'))
# put pelvis leather onto near thigh wherever pelvis is opaque and thigh is not, within pelvis bounds
out=th.copy()
m=(pel[...,3]>40)&(out[...,3]<40)
# limit to crotch region, not belt flaps far left
yy,xx=np.mgrid[0:768,0:768]
m &= (yy>=330) & (yy<=412) & (xx>=360)
out[m]=pel[m]
out[m,3]=255
Image.fromarray(out).save('collar_pants_fix/_work/thL_crotch.png')

P,L=A.load()
L=dict(L)
L['ljer']=Image.open('collar_fix/parts/leather_jerkin_torso_collar.png').convert('RGBA')
L['lpel']=Image.open('collar_pants_fix/_work/pelvis_poly.png').convert('RGBA')
L['lthL']=Image.fromarray(out)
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
for i in (0,4,8,12):
    im=render(i)
    im.save(f'collar_pants_fix/_work/thlc_{i:02d}.png')
    tiles.append(im.crop((230,260,580,620)).resize((420,432)))
s=Image.new('RGB',(420*4,432))
for k,c in enumerate(tiles):
    s.paste(c,(k*420,0))
s.save('collar_pants_fix/_work/thlc_sheet.png')
bg=Image.new('RGBA',(768,768),(210,210,210,255))
Image.alpha_composite(bg, Image.fromarray(out)).convert('RGB').crop((300,280,480,540)).resize((360,520)).save('collar_pants_fix/_work/thL_crotch_view.png')
print('ok')
