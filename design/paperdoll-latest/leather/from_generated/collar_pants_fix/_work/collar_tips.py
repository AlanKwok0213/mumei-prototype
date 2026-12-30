
from PIL import Image, ImageDraw
base='/workspace/paperdoll_1228/leather_parts_1230/from_generated/'
items=[
 ('src','collar_fix/_work/src_on_jerkin.png'),
 ('trial','collar_fix/parts/leather_jerkin_torso_collar.png'),
 ('v5','collar_pants_fix/_work/jerkin_collar_v5.png'),
]
sheet=Image.new('RGB',(3*420, 2*280),(240,240,240))
d=ImageDraw.Draw(sheet)
for k,(n,fn) in enumerate(items):
    im=Image.open(base+fn).convert('RGBA')
    bg=Image.new('RGBA', im.size, (240,240,240,255))
    bg.alpha_composite(im)
    rgb=bg.convert('RGB')
    near=rgb.crop((312,130,375,185)).resize((400,250), Image.NEAREST)
    far=rgb.crop((395,130,455,190)).resize((400,280), Image.NEAREST)
    sheet.paste(near,(k*420+8,24))
    d.text((k*420+8,4), n+' near', fill=(0,0,0))
sheet.save(base+'collar_pants_fix/_work/view/tips_near.png')
sheet=Image.new('RGB',(3*420, 320),(240,240,240))
d=ImageDraw.Draw(sheet)
for k,(n,fn) in enumerate(items):
    im=Image.open(base+fn).convert('RGBA')
    bg=Image.new('RGBA', im.size, (240,240,240,255))
    bg.alpha_composite(im)
    far=bg.convert('RGB').crop((390,128,458,195)).resize((400,300), Image.NEAREST)
    sheet.paste(far,(k*420+8,20))
    d.text((k*420+8,2), n+' far', fill=(0,0,0))
sheet.save(base+'collar_pants_fix/_work/view/tips_far.png')
print('ok')
