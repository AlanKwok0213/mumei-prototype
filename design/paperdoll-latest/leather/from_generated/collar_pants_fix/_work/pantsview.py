
import os
os.chdir('/workspace/paperdoll_1228/leather_parts_1230/from_generated')
from PIL import Image, ImageDraw
import numpy as np
src=Image.open('_work/source.jpg').convert('RGB')
src.save('collar_pants_fix/_work/view/source_full.png')
# official assembled frames
ims=[]
for i in (0,4,8,12):
    ims.append(Image.open(f'frames/frame_{i:02d}.png').convert('RGB'))
sheet=Image.new('RGB',(4*300, 420),(255,255,255))
d=ImageDraw.Draw(sheet)
for k,im in enumerate(ims):
    c=im.crop((280,250,520,700)).resize((280,525//1), Image.LANCZOS) if False else im.crop((280,260,530,760)).resize((290,580), Image.LANCZOS)
    sheet2=None
sheet=Image.new('RGB',(290*4, 600),(255,255,255))
for k,im in enumerate(ims):
    c=im.crop((270,250,540,770)).resize((280,540), Image.LANCZOS)
    sheet.paste(c,(k*290,20))
    ImageDraw.Draw(sheet).text((k*290+4,4), f'orig f{(0,4,8,12)[k]}', fill=(0,0,0))
sheet.save('collar_pants_fix/_work/view/orig_lower2.png')
# source lower
src.crop((250,350,800,1000)).resize((440,520), Image.LANCZOS).save('collar_pants_fix/_work/view/src_lower.png')
print(src.size)
