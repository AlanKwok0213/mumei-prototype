from PIL import Image, ImageDraw
tiles=[]
for label, folder in [('new','collar_fix/frames'), ('prev','frames')]:
  for i in (0,4,8,12):
    im=Image.open(f'{folder}/frame_{i:02d}.png').convert('RGB')
    c=im.crop((400,120,470,190)).resize((420,420), Image.NEAREST)
    ImageDraw.Draw(c).text((6,6), f'{label} f{i}', fill=(255,0,0))
    tiles.append(c)
out=Image.new('RGB',(420*4,420*2),(255,255,255))
for k,t in enumerate(tiles):
    out.paste(t,((k%4)*420,(k//4)*420))
out.save('collar_fix/_work/farassm.png')
