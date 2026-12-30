
import os
os.chdir('/workspace/paperdoll_1228/leather_parts_1230/from_generated')
from PIL import Image, ImageDraw
src=Image.open('collar_fix/_work/src_on_jerkin.png').convert('RGB')
tiles=[('source', src.crop((315,128,448,200)))]
for i in (0,4,8,12):
    im=Image.open(f'collar_pants_fix/_work/v5f_{i:02d}.png').convert('RGB')
    tiles.append((f'v5 f{i}', im.crop((315,110,460,210))))
    prev=Image.open(f'collar_fix/frames/frame_{i:02d}.png').convert('RGB')
    tiles.append((f'trial f{i}', prev.crop((315,110,460,210))))
W=145*3; H=100*3
sheet=Image.new('RGB',(W*3, (H+18)*3),(255,255,255))
d=ImageDraw.Draw(sheet)
for k,(name,im) in enumerate(tiles):
    x=(k%3)*W; y=(k//3)*(H+18)
    sheet.paste(im.resize((W,H), Image.NEAREST),(x,y+18))
    d.text((x+4,y+2), name, fill=(0,0,0))
sheet.save('collar_pants_fix/_work/view/collar_v5_zoom.png')
