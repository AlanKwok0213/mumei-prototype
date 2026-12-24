
import v8_emblem as E
from v8_emblem import *
base=dict(mode='stack', tw=640, crown_w=180, rings_overlap=-4)
tests=[
  (['THE NAMELESS','PATH'], dict(base, crown_dx=-125, rings_w=100, bot_scale=1.35)),
  (['NAMELESS','ROAD'], dict(base, crown_w=195, crown_dx=-130, rings_w=120, bot_scale=1.1)),
  (['PATH OF THE','NAMELESS'], dict(base, crown_dx=-125, rings_w=100, bot_scale=1.1)),
  (['THE UNNAMED','WAY'], dict(base, crown_dx=-125, rings_w=100, bot_scale=1.35)),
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
sheet.convert('RGB').save('v8_emblem_try3.png')
