
import sys, traceback, os
os.chdir('/workspace/paperdoll_1228/leather_parts_1230/from_generated')
sys.path.insert(0,'_work')
import assemble as A
import numpy as np
from PIL import Image, ImageDraw
log=open('/tmp/asm3.txt','w')
try:
    j=np.array(Image.open('collar_pants_fix/_work/jerkin_collar_v5.png').convert('RGBA'))
    ov=np.array(Image.open('collar_pants_fix/_work/collar_over_v5.png').convert('RGBA'))
    P,L=A.load()
    L=dict(L)
    L['ljer']=Image.fromarray(j)
    L['lcol']=Image.fromarray(ov)
    frames=[]
    for i in range(16):
        body=dict(A.rig.posed(P,i))
        le=A.posed_leather(P,L,i)
        Q=dict(P); Q['torso']=L['lcol']
        le['lcol']=dict(A.rig.posed(Q,i))['torso']
        layers=[]
        for n in list(A.ORDER)+['lcol']:
            layers.append((n, le[n] if n in le else body[n]))
        im,c=A.rig.layers.composite(layers,bg=(242,242,242,255))
        frames.append(im.convert('RGB'))
        log.write(f'frame {i}\n'); log.flush()
    sheet=Image.new('RGB',(4*280, 300),(255,255,255))
    for k,i in enumerate((0,4,8,12)):
        c=frames[i].crop((300,90,480,250)).resize((270,240), Image.LANCZOS)
        sheet.paste(c,(k*280,20))
        ImageDraw.Draw(sheet).text((k*280+4,4), f'v5 f{i}', fill=(0,0,0))
    sheet.save('collar_pants_fix/_work/view/collar_v5_frames.png')
    for i in (0,4,8,12):
        frames[i].save(f'collar_pants_fix/_work/v5f_{i:02d}.png')
    log.write('saved\n')
except Exception:
    log.write(traceback.format_exc())
log.close()
