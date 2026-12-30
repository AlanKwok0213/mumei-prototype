
import os
os.chdir('/workspace/paperdoll_1228/leather_parts_1230/from_generated')
from PIL import Image, ImageDraw
sheet=Image.new('RGB',(4*360, 2*280),(255,255,255))
d=ImageDraw.Draw(sheet)
for k,i in enumerate((0,4,8,12)):
    a=Image.open(f'collar_fix/frames/frame_{i:02d}.png').convert('RGB').crop((310,100,500,230))
    b=Image.open(f'collar_pants_fix/_work/v5f_{i:02d}.png').convert('RGB').crop((310,100,500,230))
    sheet.paste(a.resize((350,240), Image.LANCZOS),(k*360,20))
    sheet.paste(b.resize((350,240), Image.LANCZOS),(k*360,300))
    d.text((k*360+4,4), f'trial f{i}', fill=(0,0,0))
    d.text((k*360+4,284), f'v5 f{i}', fill=(0,0,0))
sheet.save('collar_pants_fix/_work/view/collar_v5_wide.png')
