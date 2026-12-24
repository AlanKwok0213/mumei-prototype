s=open('recruit.py').read()
# sword: hand grips handle between guard and pommel
a=s.index("    if weapon=='sword':"); b=s.index("    elif weapon=='spear':")
s=s[:a]+'''    if weapon=='sword':
        hx=XX(88); gy=Y(252)   # gy = guard height
        d.polygon(P([(hx-X(7*k),gy-X(6*k)),(hx+X(7*k),gy-X(6*k)),(hx+X(6*k),Y(432)),(hx,Y(458)),(hx-X(6*k),Y(432))]),fill=BLADE,outline=(90,92,100),width=w(1))
        d.line(P([(hx,gy-X(4*k)),(hx,Y(442))]),fill=(160,164,172),width=w(2))
        d.rounded_rectangle(B([hx-X(27*k),gy+X(5*k),hx+X(27*k),gy-X(5*k)]),radius=X(3*k),fill=BRASS,outline=(90,70,36),width=w(1))
        d.rectangle(B([hx-X(5*k),gy+X(5*k),hx+X(5*k),gy+X(34*k)]),fill=WOOD_D)
        d.ellipse(B([hx-X(8*k),gy+X(30*k),hx+X(8*k),gy+X(46*k)]),fill=BRASS,outline=(90,70,36),width=w(1))
        # hand over the grip
        d.rounded_rectangle(B([hx-X(13*k),gy+X(8*k),hx+X(13*k),gy+X(30*k)]),radius=X(9*k),fill=SKIN,outline=SKIN2,width=w(1))
'''+s[b:]
a=s.index("    elif weapon=='bow':")
s=s[:a]+'''    elif weapon=='bow':
        # bow held in the left hand, vertical; belly curves outward (left), string on the inside
        gx=XX(-104); my=Y(232)
        half=170*k
        pts=[]
        for i in range(41):
            t=i/40
            yy=my-X(half)+X(2*half)*t
            xx=gx-X(34*k)*math.sin(math.pi*t)
            pts.append((xx,yy))
        d.line(pts,fill=WOOD,width=w(8),joint='curve')
        d.line([(p[0]-X(1.5*k),p[1]) for p in pts],fill=(150,112,74),width=w(2))
        d.line([pts[0],pts[-1]],fill=(226,216,196),width=w(2))
        # nocks
        for p in (pts[0],pts[-1]):
            d.ellipse([p[0]-X(4*k),p[1]-X(4*k),p[0]+X(4*k),p[1]+X(4*k)],fill=(70,50,34))
        # grip wrap + hand
        d.line(P([(gx-X(2*k),my-X(20*k)),(gx-X(2*k),my+X(20*k))]),fill=(70,50,34),width=w(12))
        d.rounded_rectangle(B([gx-X(16*k),my-X(14*k),gx+X(12*k),my+X(16*k)]),radius=X(9*k),fill=SKIN,outline=SKIN2,width=w(1))
'''
open('recruit.py','w').write(s)

t=open('select.py').read()
t=t.replace('text(d,(960,150),"揀一名新兵出發（三人開局都係新兵，各有一把基礎武器）",f(SAN,24),PARCH,anchor=\'mm\')\n','')
t=t.replace("recruit(im,cx,bot-150,500,","recruit(im,cx,bot-128,530,")
open('select.py','w').write(t)
