import sys
sys.path.insert(0,'_work')
import assemble as A
from PIL import Image, ImageDraw
J=A.rig.joints.joints
S=90; Z=3
rows=[0,4,8,12]
out=Image.new('RGB',(2*S*Z,4*S*Z))
for r,i in enumerate(rows):
    im=Image.open(f'frames/frame_{i:02d}.png').convert('RGB')
    j=J(i)
    for c,name in enumerate(['kneeL','kneeR']):
        x,y=j[name]
        crop=im.crop((int(x-S/2),int(y-S/2),int(x+S/2),int(y+S/2))).resize((S*Z,S*Z),Image.LANCZOS)
        d=ImageDraw.Draw(crop); d.text((4,4),f'f{i} {name}',fill=(255,0,0))
        out.paste(crop,(c*S*Z,r*S*Z))
out.save('collar_fix/_work/knees_zoom.png')
print('done')
