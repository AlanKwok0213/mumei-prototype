from PIL import Image, ImageDraw
import numpy as np
rows=[]
for k in ['japanese','european','chinese']:
  for v in ['v14','v15']:
    c=Image.open(f'../../{v}/chars/char_{v}_{k}.png').convert('RGBA')
    a=np.asarray(c)[...,3]
    y=int(c.height*0.3); row=np.where(a[y]>20)[0]; x0=row.min()
    ys,xs=np.where(a>128); top=ys.min(); hx=int(np.median(xs[ys<top+60]))
    cells=[]
    for bg in [(18,22,30),(236,228,206)]:
      t=Image.new('RGBA',c.size,bg+(255,)); t.alpha_composite(c)
      cells.append(t.crop((x0-12,y-30,x0+36,y+30)).convert('RGB').resize((144,180),Image.NEAREST))
      cells.append(t.crop((hx-40,top-8,hx+40,top+40)).convert('RGB').resize((240,144),Image.NEAREST))
    rows.append((v+' '+k[:2],cells))
W=60+sum(c.width+6 for c in rows[0][1]); H=len(rows)*186
o=Image.new('RGB',(W,H),(90,90,90)); d=ImageDraw.Draw(o)
for i,(lab,cells) in enumerate(rows):
  d.text((4,i*186+80),lab,fill=(255,255,0))
  x=60
  for c in cells: o.paste(c,(x,i*186+3)); x+=c.width+6
o.save('edgeqa.png')
