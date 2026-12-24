from PIL import Image
cs=[Image.open(f'{k}_cut.png').convert('RGBA') for k in ['jp','eu','cn']]
print([c.size for c in cs], [c.getchannel('A').getextrema() for c in cs])
H=1100
for bg,name in [((255,0,255),'mag'),((20,20,20),'dark'),((235,225,200),'light')]:
  o=Image.new('RGB',(1800,H),bg); x=0
  for c in cs:
    s=H/c.height; c2=c.resize((int(c.width*s),H),Image.LANCZOS)
    o.paste(c2,(x+20,0),c2); x+=c2.width+40
  o.save(f'cut_check_{name}.png')
