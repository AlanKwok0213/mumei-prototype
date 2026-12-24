from PIL import Image
import sys, numpy as np
pre=sys.argv[1]
tiles=[]
for k in ['jp','eu','cn']:
    c=Image.open(f'{k}_{pre}.png').convert('RGBA')
    a=np.asarray(c)[...,3]
    ys,xs=np.where(a>128)
    # leftmost pixel in upper body
    band=(ys>0.15*c.height)&(ys<0.3*c.height)
    x0=max(xs[band].min()-30,0); y0=int(0.15*c.height)
    bg=Image.new('RGBA',c.size,(255,0,255,255)); bg.alpha_composite(c)
    tiles.append(bg.crop((x0,y0,x0+160,y0+200)).convert('RGB').resize((480,600),Image.NEAREST))
    # top of head
    ty=ys.min(); tx=int(np.median(xs[ys<ty+5]))
    bg2=Image.new('RGBA',c.size,(255,0,255,255)); bg2.alpha_composite(c)
    tiles.append(bg2.crop((max(tx-80,0),max(ty-20,0),max(tx-80,0)+160,max(ty-20,0)+120)).convert('RGB').resize((480,360),Image.NEAREST))
o=Image.new('RGB',(480*6,600),(40,40,40))
for i,t in enumerate(tiles): o.paste(t,(i*480,0))
o.save(f'edgez_{pre}.png')
