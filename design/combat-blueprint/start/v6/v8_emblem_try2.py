
import v8_emblem as E
from v8_emblem import *
tests=[
  (['THE NAMELESS','PATH'], dict(mode='stack', tw=640, crown_w=175, crown_dx=-150, rings_w=105)),
  (['NAMELESS','ROAD'], dict(mode='stack', tw=640, crown_w=190, crown_dx=-160, rings_w=120)),
  (['PATH OF THE','NAMELESS'], dict(mode='stack', tw=640, crown_w=180, crown_dx=-150, rings_w=105)),
  (['THE UNNAMED','WAY'], dict(mode='stack', tw=640, crown_w=175, crown_dx=-150, rings_w=105)),
]
outs=[]
for lines,L in tests:
    e,info=emblem(lines,L)
    e=e.resize((e.width//SS, e.height//SS), Image.LANCZOS)
    outs.append(e); print(lines, e.size, info)
Wd=max(o.width for o in outs)+40; Ht=sum(o.height+30 for o in outs)
sheet=Image.new('RGBA',(Wd,Ht),(232,216,182,255)); y=15
for o in outs:
    sheet.alpha_composite(o,(20,y)); y+=o.height+30
sheet.convert('RGB').save('v8_emblem_try2.png')
