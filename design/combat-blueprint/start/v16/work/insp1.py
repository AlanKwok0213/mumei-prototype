
from PIL import Image
import numpy as np
R='/workspace/mumei-combat-blueprint/start/'
def C(p,box,bg,sc=3):
    im=Image.open(p).convert('RGBA'); b=Image.new('RGBA',im.size,bg+(255,)); b.alpha_composite(im)
    c=b.convert('RGB').crop(box); return c.resize((c.width*sc,c.height*sc),Image.LANCZOS)
rows=[]
# european top
rows.append([C(R+'v15/chars/char_v15_european.png',(150,0,320,90),(255,0,255)),
             C('comp4_european.png',(150,0,320,90),(255,0,255)),
             C('wa_european.png',(150,0,320,90),(255,0,255)),
             C(R+'v13/chars/char_v13_european.png',(120,0,290,90),(255,0,255))])
# chinese eyes
rows.append([C(R+'v15/chars/char_v15_chinese.png',(150,70,290,170),(255,0,255)),
             C('comp4_chinese.png',(150,70,290,170),(255,0,255)),
             C('wa_chinese.png',(150,70,290,170),(255,0,255)),
             C(R+'v13/chars/char_v13_chinese.png',(120,50,270,160),(255,0,255))])
# japanese eyes
rows.append([C(R+'v15/chars/char_v15_japanese.png',(150,50,320,160),(255,0,255)),
             C('comp4_japanese.png',(150,50,320,160),(255,0,255)),
             C('wa_japanese.png',(150,50,320,160),(255,0,255)),
             C(R+'v13/chars/char_v13_japanese.png',(110,30,290,150),(255,0,255))])
W=max(sum(c.width+6 for c in r) for r in rows); H=sum(max(c.height for c in r)+6 for r in rows)
o=Image.new('RGB',(W,H),(90,90,90)); y=0
for r in rows:
    x=0
    for c in r: o.paste(c,(x,y)); x+=c.width+6
    y+=max(c.height for c in r)+6
o.save('insp1.png'); print(o.size)
