
from PIL import Image, ImageDraw
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/collar_pants_fix/_work/'
# crotch zoom
sheet=Image.new('RGB',(4*280, 2*300),(255,255,255))
d=ImageDraw.Draw(sheet)
for k,i in enumerate((0,4,8,12)):
    old=Image.open(base+f'ord_old_{i:02d}.png').convert('RGB')
    new=Image.open(base+f'ord_new_{i:02d}.png').convert('RGB')
    sheet.paste(old.crop((320,280,470,420)).resize((270,252), Image.NEAREST), (k*280, 18))
    sheet.paste(new.crop((320,280,470,420)).resize((270,252), Image.NEAREST), (k*280, 318))
    d.text((k*280+4,2), f'old crotch f{i}', fill=(0,0,0))
    d.text((k*280+4,302), f'new crotch f{i}', fill=(0,0,0))
sheet.save(base+'view/order_crotch.png')

# knees: full lower
sheet=Image.new('RGB',(4*300, 460),(255,255,255))
d=ImageDraw.Draw(sheet)
for k,i in enumerate((0,4,8,12)):
    new=Image.open(base+f'ord_new_{i:02d}.png').convert('RGB')
    sheet.paste(new.crop((220,430,560,760)).resize((290,280), Image.NEAREST), (k*300, 20))
    d.text((k*300+4,2), f'new knees f{i}', fill=(0,0,0))
sheet.save(base+'view/order_knees.png')
print('ok')
