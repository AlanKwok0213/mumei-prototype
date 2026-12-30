
from PIL import Image
B='/workspace/paperdoll_1228/self_rig_inplace_run/v23/parts/'
for lp,bp in [('leather_trousers_thigh_imgL.png','thigh_imgL_short_knee.png'),('leather_trousers_thigh_imgR.png','thigh_imgR_arc.png')]:
    b=Image.open(B+bp).convert('RGBA')
    l=Image.open('/workspace/paperdoll_1228/leather_parts_1230/from_generated/parts/'+lp).convert('RGBA')
    bg=Image.new('RGBA', b.size, (255,0,255,255)); bg.alpha_composite(b); bg.alpha_composite(l)
    bb=b.getbbox(); lb=l.getbbox()
    box=(min(bb[0],lb[0])-8,min(bb[1],lb[1])-8,max(bb[2],lb[2])+8,max(bb[3],lb[3])+8)
    c=bg.crop(box).convert('RGB')
    c=c.resize((c.size[0]*3,c.size[1]*3), Image.Resampling.NEAREST)
    c.save('/workspace/paperdoll_1228/leather_parts_1230/from_generated/_work/fit_'+lp)
    iso=Image.new('RGBA', l.size, (255,0,255,255)); iso.alpha_composite(l)
    iso.crop(box).convert('RGB').resize((c.size[0], c.size[1]), Image.Resampling.NEAREST).save('/workspace/paperdoll_1228/leather_parts_1230/from_generated/_work/iso_'+lp)
