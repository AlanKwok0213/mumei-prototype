
from PIL import Image, ImageDraw
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/collar_pants_fix/_work/'
for i in (0,4,8,12):
    im=Image.open(base+f'ord_new_{i:02d}.png').convert('RGB')
    d=ImageDraw.Draw(im)
    for x in range(200,600,20):
        d.line([(x,400),(x,720)], fill=(255,0,0) if x%100==0 else (255,180,180))
        if x%40==0:
            d.text((x+1,402), str(x), fill=(180,0,0))
    for y in range(400,740,20):
        d.line([(200,y),(600,y)], fill=(0,0,255) if y%100==0 else (180,180,255))
        if y%40==0:
            d.text((202,y+1), str(y), fill=(0,0,160))
    im.crop((200,400,600,740)).resize((800,680), Image.NEAREST).save(base+f'view/grid_{i:02d}.png')
print('ok')
