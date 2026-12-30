from PIL import Image, ImageDraw
tiles=[]
for i in (0,4,8,12):
    im=Image.open(f'collar_fix/frames/frame_{i:02d}.png').convert('RGB')
    c=im.crop((360,115,490,210)).resize((520,380), Image.LANCZOS)
    ImageDraw.Draw(c).text((6,6), f'new f{i}', fill=(255,0,0))
    tiles.append(c)
out=Image.new('RGB',(520*2,380*2),(255,255,255))
for k,t in enumerate(tiles):
    out.paste(t,((k%2)*520,(k//2)*380))
out.save('collar_fix/_work/farassm2.png')
