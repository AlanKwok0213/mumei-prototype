from common import *

OUT=(28,22,18)
SKIN=(214,178,146); SKIN2=(190,152,124)
STEEL=(150,148,142); STEEL_L=(182,180,172); STEEL_D=(100,98,94)
BLADE=(214,218,226); BLADE_L=(242,244,248)
WOOD=(120,86,54); WOOD_D=(80,55,35); BRASS=(180,148,72)

def P(pts): return [(X(a),X(b)) for a,b in pts]
def B(b):
    x0,y0,x1,y1=b
    return [X(min(x0,x1)),X(min(y0,y1)),X(max(x0,x1)),X(max(y0,y1))]

def rot(pts, ang, ox, oy):
    c,s=math.cos(ang),math.sin(ang)
    return [(ox+(x-ox)*c-(y-oy)*s, oy+(x-ox)*s+(y-oy)*c) for x,y in pts]

def recruit(img, cx, base, h=560, weapon='sword', head='kettle', tunic=(112,92,66), vest=True, hair=(70,50,34), belt_pouch=True):
    """Front-facing medieval recruit. cx centre, base feet y, h total height. Draws on img (RGBA-capable draw via overlay)."""
    k=h/560.0
    ov=Image.new('RGBA',img.size,(0,0,0,0)); d=ImageDraw.Draw(ov,'RGBA')
    def Y(v): return base - v*k          # v = height above feet (560 scale)
    def XX(v): return cx + v*k
    def w(v): return max(1,X(v*k))
    # ground shadow
    sh=Image.new('RGBA',img.size,(0,0,0,0)); sd=ImageDraw.Draw(sh)
    sd.ellipse(B([XX(-120),Y(-6)-X(16*k),XX(120),Y(-6)+X(18*k)]),fill=(0,0,0,130))
    sh=sh.filter(ImageFilter.GaussianBlur(X(8)))
    img.paste(Image.alpha_composite(img.convert('RGBA'),sh).convert('RGB'))

    # ---- legs
    for sgn,col in ((-1,(76,62,48)),(1,(68,56,44))):
        x0,x1=sorted([XX(sgn*8),XX(sgn*44)])
        d.polygon(P([(x0,Y(200)),(x1,Y(200)),(x1-sgn*2*k,Y(30)),(x0-sgn*2*k,Y(30))]),fill=col)
        # boot
        bx0,bx1=sorted([XX(sgn*6),XX(sgn*50)])
        d.rounded_rectangle(B([bx0,Y(64),bx1+ (X(8*k) if sgn>0 else 0),Y(0)]),radius=X(6*k),fill=(46,34,26),outline=OUT,width=w(2))
        if sgn<0:
            d.rounded_rectangle(B([bx0-X(8*k),Y(64),bx1,Y(0)]),radius=X(6*k),fill=(46,34,26),outline=OUT,width=w(2))
        # boot cuff
    for sgn in (-1,1):
        x0,x1=sorted([XX(sgn*4),XX(sgn*48)])
        d.rectangle(B([x0-(X(6*k) if sgn<0 else 0),Y(66),x1+(X(6*k) if sgn>0 else 0),Y(54)]),fill=(70,52,36))

    # ---- tunic (gambeson)
    d.polygon(P([(XX(-58),Y(392)),(XX(58),Y(392)),(XX(72),Y(176)),(XX(-72),Y(176))]),fill=tunic,outline=OUT,width=w(2))
    # hem band
    d.polygon(P([(XX(-71),Y(196)),(XX(71),Y(196)),(XX(72),Y(176)),(XX(-72),Y(176))]),fill=tuple(max(0,c-26) for c in tunic))
    # quilting lines
    qc=tuple(min(255,c+18) for c in tunic)
    for i,yy in enumerate(range(370,190,-26)):
        d.line(P([(XX(-60-i*1.2),Y(yy)),(XX(60+i*1.2),Y(yy))]),fill=qc,width=w(2))
    # leather jerkin over chest
    if vest:
        d.polygon(P([(XX(-46),Y(388)),(XX(46),Y(388)),(XX(50),Y(236)),(XX(-50),Y(236))]),fill=(94,66,42),outline=(40,28,20),width=w(2))
        # lacing
        for yy in range(372,250,-24):
            d.line(P([(XX(-10),Y(yy)),(XX(10),Y(yy-12))]),fill=(170,140,96),width=w(2))
            d.line(P([(XX(10),Y(yy)),(XX(-10),Y(yy-12))]),fill=(170,140,96),width=w(2))
    # collar
    d.polygon(P([(XX(-22),Y(394)),(XX(22),Y(394)),(XX(14),Y(372)),(XX(-14),Y(372))]),fill=SKIN2)

    # ---- arms
    sleeve=tuple(max(0,c-8) for c in tunic)
    # left arm (viewer left) hangs, holds nothing or bow
    d.line(P([(XX(-52),Y(372)),(XX(-84),Y(236))]),fill=sleeve,width=w(34))
    d.line(P([(XX(-52),Y(372)),(XX(-84),Y(236))]),fill=OUT,width=w(2)) if False else None
    d.ellipse(B([XX(-84)-X(15*k),Y(236)-X(15*k),XX(-84)+X(15*k),Y(236)+X(15*k)]),fill=SKIN)
    # right arm
    d.line(P([(XX(52),Y(372)),(XX(84),Y(236))]),fill=sleeve,width=w(34))
    d.ellipse(B([XX(84)-X(15*k),Y(236)-X(15*k),XX(84)+X(15*k),Y(236)+X(15*k)]),fill=SKIN)
    # simple padded shoulders (cloth, not plate) to read as recruit
    for sgn in (-1,1):
        d.ellipse(B([XX(sgn*54)-X(26*k),Y(392)-X(18*k),XX(sgn*54)+X(26*k),Y(392)+X(22*k)]),fill=tuple(min(255,c+10) for c in tunic),outline=OUT,width=w(2))

    # ---- belt
    d.polygon(P([(XX(-66),Y(228)),(XX(66),Y(228)),(XX(68),Y(206)),(XX(-68),Y(206))]),fill=(52,36,24))
    d.rectangle(B([XX(-10),Y(230),XX(10),Y(204)]),fill=BRASS,outline=(90,70,36),width=w(1))
    if belt_pouch:
        d.rounded_rectangle(B([XX(-56),Y(214),XX(-30),Y(180)]),radius=X(5*k),fill=(104,74,46),outline=(40,28,20),width=w(2))

    # ---- neck + head
    d.rectangle(B([XX(-14),Y(410),XX(14),Y(384)]),fill=SKIN2)
    hy=452  # head centre height
    # hair back
    d.ellipse(B([XX(-40),Y(hy+44),XX(40),Y(hy-46)]),fill=hair)
    d.ellipse(B([XX(-34),Y(hy+30),XX(34),Y(hy-40)]),fill=SKIN,outline=OUT,width=w(2))
    # ears
    d.ellipse(B([XX(-40),Y(hy+8),XX(-30),Y(hy-12)]),fill=SKIN2)
    d.ellipse(B([XX(30),Y(hy+8),XX(40),Y(hy-12)]),fill=SKIN2)
    # eyes, brows, nose, mouth
    for sgn in (-1,1):
        ex=XX(sgn*13)
        d.ellipse(B([ex-X(6*k),Y(hy+7),ex+X(6*k),Y(hy-3)]),fill=(238,232,220))
        d.ellipse(B([ex-X(3*k),Y(hy+6),ex+X(3*k),Y(hy-2)]),fill=(50,36,28))
        d.line(P([(XX(sgn*13-8),Y(hy+13)),(XX(sgn*13+8),Y(hy+12))]),fill=hair,width=w(3))
    d.line(P([(XX(0),Y(hy+2)),(XX(-3),Y(hy-10)),(XX(4),Y(hy-11))]),fill=SKIN2,width=w(2))
    d.arc(B([XX(-10),Y(hy-26),XX(10),Y(hy-14)]),20,160,fill=(120,70,60),width=w(2))

    if head=='kettle':
        # kettle hat: dome + wide brim
        d.pieslice(B([XX(-40),Y(hy+62),XX(40),Y(hy+4)]),180,360,fill=STEEL,outline=OUT,width=w(2))
        d.ellipse(B([XX(-62),Y(hy+28),XX(62),Y(hy+12)]),fill=STEEL_L,outline=OUT,width=w(2))
        d.arc(B([XX(-34),Y(hy+56),XX(20),Y(hy+14)]),200,300,fill=STEEL_L,width=w(3))
        # hair under brim sides
    elif head=='cap':
        # simple leather/iron skull cap
        d.pieslice(B([XX(-38),Y(hy+56),XX(38),Y(hy-2)]),180,360,fill=(96,70,46),outline=OUT,width=w(2))
        d.rectangle(B([XX(-39),Y(hy+24),XX(39),Y(hy+14)]),fill=(70,50,34))
        # hair peeking at sides
        d.polygon(P([(XX(-38),Y(hy+16)),(XX(-42),Y(hy-14)),(XX(-30),Y(hy-4))]),fill=hair)
        d.polygon(P([(XX(38),Y(hy+16)),(XX(42),Y(hy-14)),(XX(30),Y(hy-4))]),fill=hair)
    elif head=='hood':
        # cloth hood / coif framing the face, medieval recruit
        hc=(84,74,60)
        d.polygon(P([(XX(-50),Y(hy-34)),(XX(-52),Y(hy+16)),(XX(-40),Y(hy+52)),(XX(0),Y(hy+66)),(XX(40),Y(hy+52)),(XX(52),Y(hy+16)),(XX(50),Y(hy-34)),(XX(40),Y(hy-30)),(XX(38),Y(hy+14)),(XX(28),Y(hy+38)),(XX(0),Y(hy+46)),(XX(-28),Y(hy+38)),(XX(-38),Y(hy+14)),(XX(-40),Y(hy-30))]),fill=hc,outline=OUT,width=w(2))
        d.polygon(P([(XX(-48),Y(hy-26)),(XX(-62),Y(hy-62)),(XX(-30),Y(hy-52)),(XX(0),Y(hy-58)),(XX(30),Y(hy-52)),(XX(62),Y(hy-62)),(XX(48),Y(hy-26))]),fill=hc,outline=OUT,width=w(2))

    # ---- weapon (one basic weapon)
    if weapon=='sword':
        hx=XX(88); gy=Y(252)   # gy = guard height
        d.polygon(P([(hx-X(7*k),gy-X(6*k)),(hx+X(7*k),gy-X(6*k)),(hx+X(6*k),Y(432)),(hx,Y(458)),(hx-X(6*k),Y(432))]),fill=BLADE,outline=(90,92,100),width=w(1))
        d.line(P([(hx,gy-X(4*k)),(hx,Y(442))]),fill=(160,164,172),width=w(2))
        d.rounded_rectangle(B([hx-X(27*k),gy+X(5*k),hx+X(27*k),gy-X(5*k)]),radius=X(3*k),fill=BRASS,outline=(90,70,36),width=w(1))
        d.rectangle(B([hx-X(5*k),gy+X(5*k),hx+X(5*k),gy+X(34*k)]),fill=WOOD_D)
        d.ellipse(B([hx-X(8*k),gy+X(30*k),hx+X(8*k),gy+X(46*k)]),fill=BRASS,outline=(90,70,36),width=w(1))
        # hand over the grip
        d.rounded_rectangle(B([hx-X(13*k),gy+X(8*k),hx+X(13*k),gy+X(30*k)]),radius=X(9*k),fill=SKIN,outline=SKIN2,width=w(1))
    elif weapon=='spear':
        # spear held upright in right hand
        sx=XX(92)
        d.line(P([(sx,Y(0)+X(10*k)),(sx,Y(440))]),fill=WOOD,width=w(9))
        d.line(P([(sx-X(2*k),Y(0)+X(10*k)),(sx-X(2*k),Y(440))]),fill=(150,112,74),width=w(2))
        d.polygon(P([(sx-X(11*k),Y(440)),(sx,Y(490)),(sx+X(11*k),Y(440)),(sx+X(5*k),Y(426)),(sx-X(5*k),Y(426))]),fill=BLADE,outline=(90,92,100),width=w(1))
        d.rectangle(B([sx-X(6*k),Y(426),sx+X(6*k),Y(414)]),fill=STEEL_D)
        d.ellipse(B([sx-X(15*k),Y(236)-X(14*k),sx+X(15*k),Y(236)+X(14*k)]),fill=SKIN,outline=SKIN2,width=w(1))
    elif weapon=='bow':
        # bow held in the left hand, vertical; belly curves outward (left), string on the inside
        gx=XX(-104); my=Y(232)
        half=170*k
        pts=[]
        for i in range(41):
            t=i/40
            yy=my-half+2*half*t
            xx=gx-34*k*math.sin(math.pi*t)
            pts.append((X(xx),X(yy)))
        d.line(pts,fill=WOOD,width=w(8),joint='curve')
        d.line([(p[0]-X(1.5*k),p[1]) for p in pts],fill=(150,112,74),width=w(2))
        d.line([pts[0],pts[-1]],fill=(226,216,196),width=w(2))
        # nocks
        for p in (pts[0],pts[-1]):
            d.ellipse([p[0]-X(4*k),p[1]-X(4*k),p[0]+X(4*k),p[1]+X(4*k)],fill=(70,50,34))
        # grip wrap + hand
        d.line(P([(gx-X(2*k),my-X(20*k)),(gx-X(2*k),my+X(20*k))]),fill=(70,50,34),width=w(12))
        gxh=XX(-86)
        d.line(P([(gxh-X(4*k),my),(gx-X(2*k),my)]),fill=SKIN,width=w(16))
        d.ellipse(B([gx-X(13*k),my-X(15*k),gx+X(11*k),my+X(15*k)]),fill=SKIN,outline=SKIN2,width=w(1))
    img.paste(Image.alpha_composite(img.convert('RGBA'),ov).convert('RGB'))
