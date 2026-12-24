s=open('recruit.py').read()
old_eyes=s[s.index("    for sgn in (-1,1):\n        d.ellipse(B([XX(sgn*13)-X(4*k)"):s.index("    d.line(P([(XX(0),Y(hy+2))")]
new_eyes='''    for sgn in (-1,1):
        ex=XX(sgn*13)
        d.ellipse(B([ex-X(6*k),Y(hy+7),ex+X(6*k),Y(hy-3)]),fill=(238,232,220))
        d.ellipse(B([ex-X(3*k),Y(hy+6),ex+X(3*k),Y(hy-2)]),fill=(50,36,28))
        d.line(P([(XX(sgn*13-8),Y(hy+13)),(XX(sgn*13+8),Y(hy+12))]),fill=hair,width=w(3))
'''
s=s.replace(old_eyes,new_eyes)
old_sw=s[s.index("    if weapon=='sword':"):s.index("    elif weapon=='spear':")]
new_sw='''    if weapon=='sword':
        hx,hy2=XX(86),Y(238)
        d.polygon(P([(hx-X(7*k),hy2-X(10*k)),(hx+X(7*k),hy2-X(10*k)),(hx+X(6*k),Y(430)),(hx,Y(456)),(hx-X(6*k),Y(430))]),fill=BLADE,outline=(90,92,100),width=w(1))
        d.line(P([(hx,hy2-X(8*k)),(hx,Y(440))]),fill=(160,164,172),width=w(2))
        d.rounded_rectangle(B([hx-X(26*k),hy2-X(4*k),hx+X(26*k),hy2-X(12*k)]),radius=X(3*k),fill=BRASS)
        d.rectangle(B([hx-X(5*k),hy2-X(4*k),hx+X(5*k),hy2+X(24*k)]),fill=WOOD_D)
        d.ellipse(B([hx-X(8*k),hy2+X(22*k),hx+X(8*k),hy2+X(36*k)]),fill=BRASS)
        d.ellipse(B([hx-X(15*k),hy2-X(12*k),hx+X(15*k),hy2+X(12*k)]),fill=SKIN,outline=SKIN2,width=w(1))
'''
s=s.replace(old_sw,new_sw)
s=s.replace("d.polygon(P([(XX(-50),Y(hy-30)),(XX(-70),Y(hy-70)),(XX(70),Y(hy-70)),(XX(50),Y(hy-30))]),fill=hc,outline=OUT,width=w(2))",
"d.polygon(P([(XX(-48),Y(hy-26)),(XX(-62),Y(hy-62)),(XX(-30),Y(hy-52)),(XX(0),Y(hy-58)),(XX(30),Y(hy-52)),(XX(62),Y(hy-62)),(XX(48),Y(hy-26))]),fill=hc,outline=OUT,width=w(2))")
open('recruit.py','w').write(s)
