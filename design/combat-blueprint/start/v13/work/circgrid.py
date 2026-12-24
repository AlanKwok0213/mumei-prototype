
from PIL import Image, ImageDraw
specs=[('../../v12/02_load_game_v12.png',426,270,'load1'),('../../v12/02_load_game_v12.png',428,458,'load2'),('../../v12/02_load_game_v12.png',428,640,'load3'),
       ('../../v12/04_identity_v12.png',382,376,'id1'),('../../v12/04_identity_v12.png',658,376,'id2'),('../../v12/04_identity_v12.png',934,376,'id3')]
outs=[]
for f,cx,cy,n in specs:
    im=Image.open(f).convert('RGB').crop((cx-75,cy-75,cx+75,cy+75))
    im=im.resize((300,300),Image.NEAREST)
    d=ImageDraw.Draw(im)
    for k in range(0,150,10):
        p=k*2
        d.line([(p,0),(p,300)],fill=(255,0,0)); d.line([(0,p),(300,p)],fill=(255,0,0))
        d.text((p+1,1),str(cx-75+k),fill=(255,0,0)); d.text((1,p+1),str(cy-75+k),fill=(0,0,255))
    outs.append(im)
out=Image.new('RGB',(300*6+50,300))
for i,o in enumerate(outs): out.paste(o,(i*310,0))
out.save('circ_grid.png')
