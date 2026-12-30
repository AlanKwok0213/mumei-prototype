from PIL import Image, ImageDraw
import numpy as np
# knee positions approx from summary, crop around lower legs
crops={
0:(250,430,470,700),
4:(220,400,560,680),
8:(260,430,520,700),
12:(280,400,520,680),
}
tiles=[]
for i,box in crops.items():
    im=Image.open(f'frames/frame_{i:02d}.png').convert('RGB')
    c=im.crop(box)
    c=c.resize((c.width*2, c.height*2), Image.LANCZOS)
    ImageDraw.Draw(c).text((4,4), f'prev f{i}', fill=(255,0,0))
    tiles.append(c)
W=max(t.width for t in tiles)
H=sum(t.height for t in tiles)
out=Image.new('RGB',(W,H),(255,255,255))
y=0
for t in tiles:
    out.paste(t,(0,y)); y+=t.height
out.save('collar_pants_fix/_work/knees_prev.png')
print(out.size)
