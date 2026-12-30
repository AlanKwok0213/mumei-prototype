from PIL import Image
import numpy as np
j=Image.open('parts/leather_jerkin_torso.png').convert('RGBA')
bg=Image.new('RGBA',j.size,(220,220,220,255)); bg.alpha_composite(j)
a=bg.convert('RGB').crop((385,125,450,190)).resize((390,390),Image.NEAREST)
s=Image.open('_work/source.jpg').convert('RGB').crop((560,150,680,260)).resize((480,440),Image.LANCZOS)
f=Image.open('frames/frame_00.png').convert('RGB').crop((400,110,470,190)).resize((350,400),Image.NEAREST)
out=Image.new('RGB',(a.width+s.width+f.width,440),(255,255,255))
out.paste(a,(0,0)); out.paste(s,(a.width,0)); out.paste(f,(a.width+s.width,0))
out.save('collar_fix/_work/farcol.png')
print('done')
