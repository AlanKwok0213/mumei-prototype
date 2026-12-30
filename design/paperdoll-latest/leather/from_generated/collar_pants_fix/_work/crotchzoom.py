
import os
os.chdir('/workspace/paperdoll_1228/leather_parts_1230/from_generated')
from PIL import Image, ImageDraw
import numpy as np
sheet=Image.new('RGB',(4*320, 360),(255,255,255))
d=ImageDraw.Draw(sheet)
for k,i in enumerate(range(16)):
    pass
# 4 frames larger
sheet=Image.new('RGB',(4*340, 380),(255,255,255))
for k,i in enumerate((0,4,8,12)):
    im=Image.open(f'frames/frame_{i:02d}.png').convert('RGB')
    c=im.crop((320,280,500,470)).resize((324,342), Image.NEAREST)
    sheet.paste(c,(k*340,24))
    ImageDraw.Draw(sheet).text((k*340+4,4), f'orig crotch f{i}', fill=(0,0,0))
sheet.save('collar_pants_fix/_work/view/crotch_zoom.png')

sheet=Image.new('RGB',(4*340, 380),(255,255,255))
for k,i in enumerate((0,4,8,12)):
    im=Image.open(f'frames/frame_{i:02d}.png').convert('RGB')
    c=im.crop((250,430,560,680)).resize((340,274), Image.NEAREST)
    sheet.paste(c,(k*340,24))
    ImageDraw.Draw(sheet).text((k*340+4,4), f'orig knee f{i}', fill=(0,0,0))
sheet.save('collar_pants_fix/_work/view/knee_zoom.png')
