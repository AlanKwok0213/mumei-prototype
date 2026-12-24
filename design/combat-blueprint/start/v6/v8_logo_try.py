from v8_logo_lib import *
SS=3  # supersample relative to 1x logo pixels

def emblem(lines, tw=720, two=True, ring_on='O'):
    # render text lines, scale so widest line == tw
    sizes=[300]*len(lines)
    masks=[text_mask(t,s,tracking=6) for t,s in zip(lines,sizes)]
    widest=max(m.width for m in masks)
    scale=tw/widest
    imgs=[]
    for m in masks:
        nw=int(m.width*scale); nh=int(m.height*scale)
        mm=m.resize((nw*SS//1, nh*SS), Image.LANCZOS) if False else m.resize((nw*SS, nh*SS), Image.LANCZOS)
        st,pad=styled(mm, k=SS*scale*(300/150)*0.9)
        imgs.append(st)
    # ornaments scaled: original logo_cut ornaments; banner width ~ banner of original 1157 wide
    banner=Image.open('v8_banner_extract.png').convert('RGBA')
    banner=banner.crop(banner.getchannel('A').point(lambda v:255 if v>10 else 0).getbbox())
    crown=Image.open('v8_crown_final.png').convert('RGBA')
    rings=Image.open('v8_rings_b.png').convert('RGBA')
    return imgs, banner, crown, rings, scale

imgs,banner,crown,rings,scale=emblem(['THE NAMELESS','PATH'])
for i in imgs: print(i.size)
print('banner',banner.size,'crown',crown.size,'rings',rings.size)
