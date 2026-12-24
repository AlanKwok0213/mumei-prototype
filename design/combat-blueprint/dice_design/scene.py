exec(open('mock.py').read())

PX0,PY0,PX1,PY1=300,566,1620,1058
# columns
AX0,AX1=322,852      # roll area
KX0,KX1=866,1096     # keep area
CX0,CX1=1110,1598    # combos
ZY0,ZY1=664,946

def frame(title_right):
    new_canvas()
    popup(PX0,PY0,PX1,PY1,"擲骰 · 組合",title_right)
    text(PX0+22,PY0+76,"例子：基礎骰 2 粒　＋　長劍 1 粒　＋　匕首 1 粒　＋　職業技能骰 1 粒　＝　共 5 粒",F(SAN,18),(214,200,172))
    legend(PX1-22-330,PY0+76,16)

def sources():
    zone(322,954,1598,1000,(40,30,22),(120,96,52),1)
    text(338,977,"骰仔來源（例子）：",F(SANB,16),GOLDL)
    x=338+d.textlength("骰仔來源（例子）：",font=F(SANB,16))
    text(x,977,"基礎骰 ×2（每個職業都有）　·　長劍 ×1　·　匕首 ×1　·　職業技能骰 ×1（職業道具）",F(SAN,16),(214,200,172))
    text(338+d.textlength("骰仔來源（例子）：基礎骰 ×2（每個職業都有）　·　長劍 ×1　·　匕首 ×1　·　職業技能骰 ×1（職業道具）",font=F(SAN,16))+24,977,"",F(SAN,16),PARCH)

def bottoms():
    y=1010
    text(338,y+22,"身上 buff 都會影響骰仔數量（你已定）",F(SAN,15),MUTED)

# ================= image 1 =================
frame("你的回合 · 第 1 次擲骰")
# roll area
zone(AX0,ZY0,AX1,ZY1,(104,76,46),(150,112,64),3)
d.rounded_rectangle([AX0+5,ZY0+5,AX1-5,ZY1-5],radius=6,outline=(80,56,32),width=2)
for yy in range(ZY0+40,ZY1,46):
    d.line([AX0+8,yy,AX1-8,yy],fill=(92,66,40),width=1)
text(AX0+16,ZY0+20,"擲骰區",F(SER,20),PARCH)
text(AX1-16,ZY0+20,"撳骰仔可以放入保留區（建議）",F(SAN,15),(226,208,170),'rm')
roll=[(412,772,'basic','shield',-7,None),
      (582,752,'weapon','heavy',5,None),
      (752,776,'class','skill',-4,None),
      (490,880,'weapon','blank',8,None)]
for cx,cy,t,g,a,st in roll:
    die(cx,cy,84,t,g,a,st)
names={(412,772):"基礎骰",(582,752):"長劍",(752,776):"職業技能骰",(490,880):"匕首"}
for (cx,cy),n in names.items():
    tag(cx,cy+52,n,(150,120,70))

# keep area
zone(KX0,ZY0,KX1,ZY1,(44,58,40),(KEEP_COL),2)
text((KX0+KX1)/2,ZY0+20,"保留區（建議）",F(SER,20),(200,230,190),'mm')
die(936,766,80,'basic','sword',-3,'keep')
tag(1036,754,"基礎骰",(150,120,70))
die(936,876,80,'weapon','thrust',4,'keep')
tag(1036,864,"匕首",(150,120,70))

# combos
zone(CX0,ZY0,CX1,ZY1,(40,30,22),(120,96,52),2)
text(CX0+16,ZY0+20,"可用組合（建議）",F(SER,20),GOLDL)
text(CX1-16,ZY0+20,"撳組合名發動",F(SAN,15),MUTED,'rm')
combos=[("攻擊",[('basic','sword')],"(1 粒)"),
        ("突刺",[('weapon','thrust')],"(匕首)"),
        ("防禦",[('basic','shield')],"(1 粒)"),
        ("重擊",[('weapon','heavy')],"(長劍)"),
        ("職業技能",[('class','skill')],"(效果未定)")]
ry=ZY0+44
for name,need,note in combos:
    d.rounded_rectangle([CX0+12,ry,CX1-12,ry+44],radius=6,fill=(66,48,32),outline=(150,120,70),width=1)
    x=CX0+24
    for t,g in need:
        mini_die(x+17,ry+22,30,t,g); x+=42
    text(x+6,ry+22,name,F(SER,21),PARCH)
    text(CX1-26,ry+22,note,F(SAN,15),MUTED,'rm')
    ry+=48

sources()
# bottom buttons row
by0,by1=1010,1048
# reroll info
text(338,by0+19,"重擲：",F(SANB,17),GOLDL)
text(338+58,by0+19,"建議由裝備能力提供，例子：匕首俾 1 次",F(SAN,16),(214,200,172))
# pips
button(1080,by0,1290,by1,"重擲其餘骰仔（剩 1 次）",(70,58,42),fs=18)
button(1304,by0,1450,by1,"結束回合",(120,80,36),fs=21)
text(1470,by0+19,"",F(SAN,15),MUTED)
im.save('無銘之途_擲骰設計_1_擲骰組合.png')

# ================= image 2 =================
frame("你的回合 · 已揀組合")
zone(AX0,ZY0,AX1,ZY1,(104,76,46),(150,112,64),3)
d.rounded_rectangle([AX0+5,ZY0+5,AX1-5,ZY1-5],radius=6,outline=(80,56,32),width=2)
for yy in range(ZY0+40,ZY1,46):
    d.line([AX0+8,yy,AX1-8,yy],fill=(92,66,40),width=1)
text(AX0+16,ZY0+20,"擲骰區",F(SER,20),PARCH)
text(AX1-16,ZY0+20,"未揀中嘅骰仔留低",F(SAN,15),(226,208,170),'rm')
roll2=[(412,772,'basic','shield',-7),
      (582,752,'weapon','heavy',5),
      (752,776,'class','skill',-4),
      (490,880,'weapon','blank',8)]
for cx,cy,t,g,a in roll2:
    die(cx,cy,84,t,g,a)
for (cx,cy,t,g,a),n in zip(roll2,["基礎骰","長劍","職業技能骰","匕首"]):
    tag(cx,cy+52,n,(150,120,70))

zone(KX0,ZY0,KX1,ZY1,(44,58,40),KEEP_COL,2)
text((KX0+KX1)/2,ZY0+20,"保留區（建議）",F(SER,20),(200,230,190),'mm')
die(936,766,80,'basic','sword',-3,'sel',num=1)
tag(1036,754,"基礎骰",(150,120,70))
die(936,876,80,'weapon','thrust',4,'sel',num=2)
tag(1036,864,"匕首",(150,120,70))

# combo panel: selected combo + body part
zone(CX0,ZY0,CX1,ZY1,(40,30,22),SEL_COL,2)
text(CX0+16,ZY0+20,"已揀組合（建議）",F(SER,20),SEL_COL)
d.rounded_rectangle([CX0+12,ZY0+40,CX1-12,ZY0+96],radius=6,fill=(84,58,30),outline=SEL_COL,width=2)
mini_die(CX0+44,ZY0+68,32,'basic','sword')
text(CX0+68,ZY0+68,"＋",F(SANB,20),PARCH,'mm')
mini_die(CX0+94,ZY0+68,32,'weapon','thrust')
text(CX0+122,ZY0+68,"貫刺",F(SER,24),PARCH)
text(CX1-26,ZY0+68,"例子：傷害較高嘅攻擊",F(SAN,15),MUTED,'rm')

text(CX0+16,ZY0+122,"揀攻擊部位（建議：發動攻擊組合時揀）",F(SANB,17),GOLDL)
parts=["頭","左手","右手","身體","腳"]
bw=(CX1-CX0-24-4*8)/5
for i,p in enumerate(parts):
    x0=CX0+12+i*(bw+8)
    sel = p=="右手"
    d.rounded_rectangle([x0,ZY0+142,x0+bw,ZY0+186],radius=6,fill=(120,80,36) if sel else (60,48,36),outline=SEL_COL if sel else (150,120,70),width=3 if sel else 1)
    text(x0+bw/2,ZY0+164,p,F(SER,20),PARCH,'mm')
text(CX0+16,ZY0+210,"每個部位都有機會 miss（你已定）",F(SAN,15),MUTED)
text(CX0+16,ZY0+236,"用咗嘅骰仔會離開，其餘骰仔可以繼續組合",F(SAN,15),MUTED)

sources()
by0,by1=1010,1048
text(338,by0+19,"重擲：",F(SANB,17),GOLDL)
text(338+58,by0+19,"建議由裝備能力提供，例子：匕首俾 1 次",F(SAN,16),(214,200,172))
button(1080,by0,1290,by1,"發動「貫刺」",(120,80,36),fs=21)
button(1304,by0,1450,by1,"取消",(60,50,42),fs=21)
im.save('無銘之途_擲骰設計_2_揀組合部位.png')
print('ok')
