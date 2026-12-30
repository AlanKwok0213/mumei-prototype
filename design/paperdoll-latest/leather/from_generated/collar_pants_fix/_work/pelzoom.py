from PIL import Image, ImageDraw
tiles=[]
for i in (0,4,8,12):
    im=Image.open(f'collar_pants_fix/_work/trypel_{i:02d}.png').convert('RGB')
    c=im.crop((320,280,480,460)).resize((400,450), Image.LANCZOS)
    ImageDraw.Draw(c).text((4,4), f'try f{i}', fill=(255,0,0))
    tiles.append(c)
    p=Image.open(f'frames/frame_{i:02d}.png').convert('RGB')
    q=p.crop((320,280,480,460)).resize((400,450), Image.LANCZOS)
    ImageDraw.Draw(q).text((4,4), f'prev f{i}', fill=(255,0,0))
    tiles.append(q)
out=Image.new('RGB',(800,450*4))
for k in range(4):
    out.paste(tiles[k*2+1], (0, k*450))
    out.paste(tiles[k*2], (400, k*450))
out.save('collar_pants_fix/_work/pelzoom.png')
