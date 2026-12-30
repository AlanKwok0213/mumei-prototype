from PIL import Image, ImageDraw
tiles=[]
for i in (0,4,8,12):
    im=Image.open(f'collar_fix/frames/frame_{i:02d}.png').convert('RGB')
    c=im.crop((340,110,500,220)).resize((480,330), Image.LANCZOS)
    d=ImageDraw.Draw(c); d.text((6,6), f'f{i}', fill=(255,0,0))
    tiles.append(c)
    prev=Image.open(f'frames/frame_{i:02d}.png').convert('RGB')
    p=prev.crop((340,110,500,220)).resize((480,330), Image.LANCZOS)
    ImageDraw.Draw(p).text((6,6), f'prev f{i}', fill=(255,0,0))
    tiles.append(p)
out=Image.new('RGB',(960,330*4),(255,255,255))
for k,t in enumerate(tiles):
    out.paste(t,((k%2)*480,(k//2)*330))
out.save('collar_fix/_work/assmzoom2.png')
print(im.size)
