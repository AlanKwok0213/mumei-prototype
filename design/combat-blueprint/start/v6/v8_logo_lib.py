import sys
sys.path.insert(0, '/workspace/mumei-combat-blueprint/start')
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
from scipy import ndimage
import os
os.chdir('/workspace/mumei-combat-blueprint/start/v6')

CINZEL='/usr/share/fonts/truetype/sand-box/google/Cinzel/Cinzel-VariableFont_wght.ttf'
def cinzel(s):
    f=ImageFont.truetype(CINZEL,int(s)); f.set_variation_by_axes([900]); return f

def text_mask(text, size, tracking=0):
    font=cinzel(size)
    tmp=ImageDraw.Draw(Image.new('L',(10,10)))
    widths=[tmp.textlength(ch,font=font) for ch in text]
    pad=60
    Wd=int(sum(widths)+tracking*(len(text)-1))+pad*2; Ht=int(size*2)+pad*2
    mask=Image.new('L',(Wd,Ht),0); md=ImageDraw.Draw(mask)
    x=pad
    for ch,w in zip(text,widths):
        md.text((x,pad),ch,font=font,fill=255)
        x+=w+tracking
    bb=mask.getbbox()
    return mask.crop(bb)

def styled(mask, k=1.0):
    # k scales bevel thickness
    pad=int(30*k)+4
    m0=Image.new('L',(mask.width+2*pad, mask.height+2*pad),0); m0.paste(mask,(pad,pad))
    m=np.array(m0)>127
    dist=ndimage.distance_transform_edt(~m)
    H,W=m.shape
    out=np.zeros((H,W,4),np.uint8)
    layers=[(12,(24,22,24)),(9.5,(110,112,118)),(8,(214,216,222)),(6.2,(240,242,246)),(4.6,(170,172,178)),(2.6,(70,70,76)),(1.2,(30,28,30))]
    for rad,col in layers:
        lay=dist<=rad*k
        out[lay,:3]=col; out[lay,3]=255
    yy=np.linspace(0,1,H)[:,None]
    fill=np.zeros((H,W,3))
    fill[...,0]=14+22*yy; fill[...,1]=13+20*yy; fill[...,2]=15+22*yy
    out[m,:3]=fill[m]; out[m,3]=255
    # subtle top highlight inside letters
    inner_top = m & (np.roll(m, int(3*k), axis=0)==False)
    return Image.fromarray(out), pad

def make_logo(lines, sizes, tracking=2):
    # lines: list of strings top->bottom
    masks=[text_mask(t,s,tracking) for t,s in zip(lines,sizes)]
    styleds=[styled(mk) for mk in masks]
    banner=Image.open('v8_banner_extract.png').convert('RGBA')
    banner=banner.crop(banner.getchannel('A').point(lambda v:255 if v>10 else 0).getbbox())
    crown=Image.open('v8_crown_final.png').convert('RGBA')
    rings=Image.open('v8_rings_b.png').convert('RGBA')
    rings=rings.crop(rings.getchannel('A').point(lambda v:255 if v>10 else 0).getbbox())
    return masks, styleds, banner, crown, rings
