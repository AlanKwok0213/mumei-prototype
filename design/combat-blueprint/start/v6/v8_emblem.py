from v8_logo_lib import *
SS=4

def line_img(text, target_w=None, cap=None, tracking=6, max_w=None, bev=1.0):
    m=text_mask(text,300,tracking)
    if target_w is not None: s=target_w/m.width
    else: s=cap/m.height
    if max_w is not None and m.width*s>max_w: s=max_w/m.width
    mm=m.resize((max(1,int(round(m.width*s*SS))), max(1,int(round(m.height*s*SS)))), Image.LANCZOS)
    capr=m.height*s
    st,pad=styled(mm,k=SS*capr/150*bev)
    return st, pad/SS, (mm.width/SS, mm.height/SS)  # pad in 1x

def load(f):
    im=Image.open(f).convert('RGBA')
    bb=im.getchannel('A').point(lambda v:255 if v>8 else 0).getbbox()
    return im.crop(bb)
crown=load('v8_crown_final.png')
rings=load('v8_rings_h.png')
banner=load('v8_banner_extract.png')

def rs(im, w=None, h=None):
    if w is None: w=im.width*h/im.height
    if h is None: h=im.height*w/im.width
    return im.resize((int(round(w*SS)), int(round(h*SS))), Image.LANCZOS)

def emblem(lines, layout):
    """layout dict:
    mode 'stack' or 'single'
    """
    L=layout
    canvas=Image.new('RGBA',(1400*SS,900*SS),(0,0,0,0))
    ox,oy=200,200  # offset
    placed=[]
    if L['mode']=='stack':
        top,tp,tsz=line_img(lines[0], target_w=L['tw'], bev=L.get('bev',1.0))
        bot,bp,bsz=line_img(lines[1], cap=tsz[1]*L.get('bot_scale',1.0), max_w=L['tw']*0.95, bev=L.get('bev',1.0))
        tx=ox; ty=oy
        # top line glyph box: image starts pad before glyph
        canvas.alpha_composite(top,(int((tx-tp)*SS),int((ty-tp)*SS)))
        by=ty+tsz[1]+L.get('gap',14)
        bx=tx+(tsz[0]-bsz[0])/2 + L.get('bot_dx',0)
        canvas.alpha_composite(bot,(int((bx-bp)*SS),int((by-bp)*SS)))
        text_left=tx; text_right=tx+tsz[0]; text_top=ty; text_bot=by+bsz[1]
        info=dict(tsz=tsz,bsz=bsz,by=by)
    else:
        top,tp,tsz=line_img(lines[0], target_w=L['tw'], bev=L.get('bev',1.0))
        tx=ox; ty=oy
        canvas.alpha_composite(top,(int((tx-tp)*SS),int((ty-tp)*SS)))
        text_left=tx; text_right=tx+tsz[0]; text_top=ty; text_bot=ty+tsz[1]
        info=dict(tsz=tsz)
    # banner
    bw=L.get('banner_w', (text_right-text_left)*1.22)
    bnr=rs(banner,w=bw)
    bcx=(text_left+text_right)/2 + L.get('banner_dx',0)
    btop=text_bot+L.get('banner_gap',-6)
    canvas.alpha_composite(bnr,(int((bcx-bw/2)*SS),int(btop*SS)))
    # crown at left, overlapping
    cw=L.get('crown_w',190)
    cr=rs(crown,w=cw)
    cx=text_left+L.get('crown_dx',-cw*0.55)
    cy=L.get('crown_cy', (text_top+text_bot)/2) 
    canvas.alpha_composite(cr,(int(cx*SS),int((cy-cr.height/SS/2)*SS)))
    # rings
    rw=L.get('rings_w',120)
    rg=rs(rings,w=rw)
    rcx=L.get('rings_cx', text_left+(text_right-text_left)*0.72)
    rbot=text_top+L.get('rings_overlap',30)
    canvas.alpha_composite(rg,(int((rcx-rw/2)*SS),int((rbot-rg.height/SS)*SS)))
    bb=canvas.getchannel('A').point(lambda v:255 if v>4 else 0).getbbox()
    return canvas.crop(bb), info

if __name__=='__main__' and False:
    tests=[
      (['THE NAMELESS','PATH'], dict(mode='stack', tw=600)),
      (['NAMELESS','ROAD'], dict(mode='stack', tw=600)),
      (['PATH OF THE','NAMELESS'], dict(mode='stack', tw=600)),
      (['THE UNNAMED','WAY'], dict(mode='stack', tw=600)),
    ]
    outs=[]
    for lines,L in tests:
        e,info=emblem(lines,L)
        e=e.resize((e.width//SS, e.height//SS), Image.LANCZOS)
        outs.append(e); print(lines, e.size, info)
    Wd=max(o.width for o in outs)+40; Ht=sum(o.height+30 for o in outs)
    sheet=Image.new('RGBA',(Wd,Ht),(232,216,182,255)); y=15
    for o in outs:
        sheet.alpha_composite(o,(20,y)); y+=o.height+30
    sheet.convert('RGB').save('v8_emblem_try1.png')
