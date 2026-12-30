import sys, os
sys.path.insert(0,'_work')
import assemble as A
import numpy as np, cv2
from PIL import Image
P,L=A.load()
j=np.array(L['ljer']).copy()
H,W=j.shape[:2]
yy,xx=np.mgrid[0:H,0:W]
# near shoulder collar: left flap, above the fold line
col=(j[...,3]>0) & (xx<384) & (yy<178)
# smooth the lower boundary a bit by keeping only connected to top
ov=j.copy()
ov[...,3]=np.where(col, j[...,3], 0)
Image.fromarray(ov).save('collar_fix/parts/leather_jerkin_collar_over.png')
L2=dict(L); L2['lcol']=Image.fromarray(ov)
order=list(A.ORDER)+['lcol']
def render(i, overlay=True):
    body=dict(A.rig.posed(P,i))
    le=A.posed_leather(P,L,i)
    Q=dict(P); Q['torso']=L2['lcol']
    le['lcol']=dict(A.rig.posed(Q,i))['torso']
    layers=[]
    for n in order:
        if n=='lcol' and not overlay: continue
        layers.append((n, le[n] if n in le else body[n]))
    im,c=A.rig.layers.composite(layers,bg=(242,242,242,255))
    return im.convert('RGB')
tiles=[]
for i in (0,4,8,12):
    im=render(i,True)
    im.save(f'collar_fix/_work/trycol_{i:02d}.png')
    tiles.append(im.crop((310,100,480,230)).resize((340,260),Image.LANCZOS))
out=Image.new('RGB',(340*4,260))
for k,t in enumerate(tiles): out.paste(t,(k*340,0))
out.save('collar_fix/_work/trycol_sheet.png')
print('done')
