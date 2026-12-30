from PIL import Image, ImageDraw
tiles=[]
for i in (0,4,8,12):
    im=Image.open(f'collar_fix/frames/frame_{i:02d}.png').convert('RGB')
    c=im.crop((330,110,460,210)).resize((520,400), Image.LANCZOS)
    d=ImageDraw.Draw(c); d.text((6,6), f'f{i}', fill=(255,0,0))
    tiles.append(c)
out=Image.new('RGB',(520*2,400*2),(255,255,255))
for k,t in enumerate(tiles):
    out.paste(t,((k%2)*520,(k//2)*400))
out.save('collar_fix/_work/assmzoom.png')
src=Image.open('_work/source.jpg').convert('RGB')
print('source', src.size)
src.crop((250,40,780,420)).save('collar_fix/_work/source_collar_big.png')
