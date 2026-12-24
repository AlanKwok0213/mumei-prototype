from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
fonts={
 'cinzel':'/usr/share/fonts/truetype/sand-box/google/Cinzel/Cinzel-VariableFont_wght.ttf',
 'cinzeldec':'/usr/share/fonts/truetype/sand-box/google/Cinzel Decorative/CinzelDecorative-Black.ttf',
 'grenze':'/usr/share/fonts/truetype/sand-box/google/Grenze/Grenze-VariableFont_wght.ttf',
}
def load(p,s,w=None):
    f=ImageFont.truetype(p,s)
    if w:
        try: f.set_variation_by_axes([w])
        except Exception as e: pass
    return f
S=2
def bevel_text(text, font, tracking=0):
    # render mask
    tmp=Image.new('L',(10,10)); d=ImageDraw.Draw(tmp)
    widths=[d.textlength(ch,font=font) for ch in text]
    Wd=int(sum(widths)+tracking*(len(text)-1))+80; Ht=font.size*2+80
    mask=Image.new('L',(Wd,Ht),0); md=ImageDraw.Draw(mask)
    x=40
    for ch,w in zip(text,widths):
        md.text((x,40),ch,font=font,fill=255)
        x+=w+tracking
    bb=mask.getbbox()
    return mask
from scipy import ndimage
def dilate(mask, r):
    m=np.array(mask)>127
    dd=ndimage.distance_transform_edt(~m)
    return Image.fromarray(((dd<=r)*255).astype('uint8'))
def style(mask):
    m=np.array(mask)>127
    def dl(rad):
        return np.array(dilate(Image.fromarray((m*255).astype('uint8')), rad))>127
    H,W=m.shape
    out=np.zeros((H,W,4),np.uint8)
    layers=[(dl(11),(22,20,22)),(dl(8),(120,122,128)),(dl(6),(232,234,238)),(dl(3),(150,152,158)),(dl(1.5),(60,60,66))]
    for lay,col in layers:
        out[lay,:3]=col; out[lay,3]=255
    # fill: vertical gradient black -> dark charcoal
    ys=np.linspace(0,1,H)[:,None]
    fill=np.stack([18+20*ys,17+18*ys,19+20*ys],axis=-1).repeat(W,axis=1)
    out[m,:3]=fill[m]; out[m,3]=255
    return Image.fromarray(out)
sheet=Image.new('RGB',(1400,900),(235,220,190))
y=10
for name,p in fonts.items():
    f=load(p,110,900)
    t=style(bevel_text('NAMELESS PATH',f,2))
    t.thumbnail((1350,280))
    sheet.paste(t,(10,y),t); y+=290
sheet.save('v8_font_test.png')
