
import os
os.chdir('/workspace/paperdoll_1228/leather_parts_1230/from_generated')
from PIL import Image, ImageDraw
rows=[]
for i in (0,4,8,12):
    a=Image.open(f'collar_fix/frames/frame_{i:02d}.png').convert('RGB').crop((320,115,470,205))
    b=Image.open(f'collar_pants_fix/_work/v5f_{i:02d}.png').convert('RGB').crop((320,115,470,205))
    rows.append((i,a,b))
src=Image.open('collar_fix/_work/src_on_jerkin.png').convert('RGB').crop((315,128,450,205))
W,H=150*3,90*3
sheet=Image.new('RGB',(W*2+10, H*4 + 80),(255,255,255))
sheet.paste(src.resize((int(src.width*3), int(src.height*3)), Image.NEAREST),(0,16))
d=ImageDraw.Draw(sheet)
d.text((4,2),'source',fill=(0,0,0))
y=H+20
for i,a,b in rows:
    sheet.paste(a.resize((W,H), Image.NEAREST),(0,y+16))
    sheet.paste(b.resize((W,H), Image.NEAREST),(W+10,y+16))
    d.text((4,y+2), f'trial f{i}', fill=(0,0,0))
    d.text((W+14,y+2), f'v5 f{i}', fill=(0,0,0))
    y += H+16
sheet.save('collar_pants_fix/_work/view/collar_v5_zoom2.png')
