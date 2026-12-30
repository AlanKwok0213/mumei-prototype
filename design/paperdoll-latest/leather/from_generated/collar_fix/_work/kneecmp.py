import sys
sys.path.insert(0,'_work')
import assemble as A
import numpy as np
from PIL import Image, ImageDraw
P,L=A.load()
J=A.rig.joints.joints
S=70; Z=4
rows=[0,4,8,12]
out=Image.new('RGB',(2*S*Z,4*S*Z))
for r,i in enumerate(rows):
    im=Image.open(f'frames/frame_{i:02d}.png').convert('RGB')
    j=J(i)
    for c,kn in enumerate(['kneeL','kneeR']):
        x,y=j[kn]
        crop=im.crop((int(x-S/2),int(y-S/2),int(x+S/2),int(y+S/2))).resize((S*Z,S*Z),Image.NEAREST)
        ImageDraw.Draw(crop).text((4,4),f'f{i} {kn}',fill=(255,0,0))
        out.paste(crop,(c*S*Z,r*S*Z))
out.save('collar_fix/_work/knee_near.png')
print('done')
