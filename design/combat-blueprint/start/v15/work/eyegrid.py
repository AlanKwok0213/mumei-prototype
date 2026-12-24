from PIL import Image, ImageDraw, ImageFont
import numpy as np, sys
tag=sys.argv[1]; src=sys.argv[2]
cent={'japanese':(209,93),'european':(222,103),'chinese':(216,113)}
F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',13)
tiles=[]
for k in ['japanese','european','chinese']:
  c=Image.open(f'{src}/char_{tag}_{k}.png').convert('RGBA')
  ex,ey=cent[k]
  box=(ex-45,ey-25,ex+45,ey+25)
  t=Image.new('RGBA',c.size,(20,24,30,255)); t.alpha_composite(c); t=t.crop(box).convert('RGB')
  s=8; t=t.resize((90*s,50*s),Image.NEAREST)
  d=ImageDraw.Draw(t)
  for gx in range(0,91,5):
    X=box[0]+gx
    d.line((gx*s,0,gx*s,50*s),fill=(255,0,255) if X%10==0 else (70,70,70))
    if X%10==0: d.text((gx*s+2,2),str(X),fill=(0,255,0),font=F)
  for gy in range(0,51,5):
    Y=box[1]+gy
    d.line((0,gy*s,90*s,gy*s),fill=(255,0,255) if Y%10==0 else (70,70,70))
    if Y%10==0: d.text((2,gy*s+2),str(Y),fill=(0,255,0),font=F)
  tiles.append(t)
o=Image.new('RGB',(720,400*3))
for i,t in enumerate(tiles): o.paste(t,(0,i*400))
o.save(f'eyegrid_{tag}.png')
