
from PIL import Image
ims=[]
for k in ['japanese','european','chinese']:
    im=Image.open('../chars/char_v13_'+k+'.png').convert('RGBA')
    bg=Image.new('RGBA',im.size,(255,0,255,255)); bg.alpha_composite(im)
    ims.append(bg.convert('RGB').crop((0,0,im.width,380)))
    ims.append(bg.convert('RGB').crop((0,im.height-300,im.width,im.height)))
W=sum(i.width for i in ims)+50
out=Image.new('RGB',(W,700),(255,255,255)); x=0
for i in ims:
    out.paste(i,(x,0)); x+=i.width+10
out.save('edgechk.png'); print(out.size)
