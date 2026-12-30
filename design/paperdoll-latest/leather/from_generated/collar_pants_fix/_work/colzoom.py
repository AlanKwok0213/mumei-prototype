
from PIL import Image, ImageDraw
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
src=Image.open(base+'collar_fix/_work/src_on_jerkin.png').convert('RGB')
sheet=Image.new('RGB',(5*300, 280),(255,255,255))
d=ImageDraw.Draw(sheet)
sheet.paste(src.crop((310,120,460,210)).resize((290,174), Image.LANCZOS),(4,24))
d.text((4,4),'source', fill=(0,0,0))
for k,i in enumerate((0,4,8,12)):
    im=Image.open(base+f'collar_pants_fix/_work/v5f_{i:02d}.png').convert('RGB')
    sheet.paste(im.crop((310,110,470,220)).resize((290,200), Image.LANCZOS), ((k+1)*300+4,24))
    d.text(((k+1)*300+4,4), f'v5 f{i}', fill=(0,0,0))
sheet.save(base+'collar_pants_fix/_work/view/v5_assembled_collar.png')

# bigger individual
for i in (0,4,8,12):
    im=Image.open(base+f'collar_pants_fix/_work/v5f_{i:02d}.png').convert('RGB')
    im.crop((310,110,470,220)).resize((640,440), Image.NEAREST).save(base+f'collar_pants_fix/_work/view/v5c_{i:02d}.png')
print('ok')
