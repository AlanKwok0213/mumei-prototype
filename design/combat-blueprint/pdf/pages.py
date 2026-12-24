from PIL import Image, ImageDraw, ImageFont
SER='/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'
SAN='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'
def F(p,s): return ImageFont.truetype(p,s,index=3)  # HK
W,H=1584,1224  # letter landscape at 144 dpi
B='/workspace/mumei-combat-blueprint/'
pages=[
 (B+'layout_v4.png',"一、戰鬥畫面佈局",
  ["上半部係打鬥畫面，佔畫面一半；下面一半係裝備欄同背包，兩塊分開。",
   "裝備欄同背包可以係唔規則形狀，背包一定大過裝備欄。"]),
 (B+'dice_roll_mockup.png',"二、擲骰子時（初稿）",
  ["骰仔擺喺右下角，當時標明係暫定位置。",
   "後來改為擲骰結果用彈出視窗顯示，見最後兩頁。"]),
 (B+'ux/combat_ux.png',"三、中世紀風格界面",
  ["上半部加咗石牆大廳、角色頭像同血條，敵人身上標出可以揀嚟攻擊嘅部位。",
   "右下角仲係擲出嚟嘅骰仔，之後改用彈出視窗。"]),
 (B+'ux/combat_ux_popup.png',"四、下面一半改用彈出視窗",
  ["圖入面三個彈出視窗係三個唔同情況：道具詳情、職業道具放入裝備欄、骰面。",
   "實際玩嘅時候一次只會開一個。"]),
 (B+'ux/combat_ux_dice_closed.png',"五、最新：未擲骰時",
  ["右下角條骰仔欄已經拎走，下面一半淨係得裝備欄同背包，兩個都闊咗。"]),
 (B+'ux/combat_ux_dice_popup.png',"六、最新：擲骰後",
  ["「擲骰結果」用彈出視窗喺中間出現，撳任何一粒骰仔可以睇佢嘅六個骰面。",
   "「重擲一次」係沿用舊原型嘅掣，保留唔保留未定。"]),
]
outs=[]
for i,(p,title,lines) in enumerate(pages,1):
    pg=Image.new('RGB',(W,H),(250,246,238)); d=ImageDraw.Draw(pg)
    d.rectangle([0,0,W,96],fill=(46,34,26))
    d.text((60,48),"《無銘之途》戰鬥界面圖",font=F(SER,40),fill=(236,210,140),anchor='lm')
    d.text((W-60,48),f"{i+3} / {len(pages)+3}",font=F(SAN,26),fill=(220,206,180),anchor='rm')
    d.text((60,140),title,font=F(SER,38),fill=(70,44,26),anchor='lm')
    im=Image.open(p).convert('RGB')
    maxw,maxh=W-120,860
    sc=min(maxw/im.width,maxh/im.height)
    im=im.resize((int(im.width*sc),int(im.height*sc)),Image.LANCZOS)
    x=(W-im.width)//2; y=180+(maxh-im.height)//2
    d.rectangle([x-3,y-3,x+im.width+2,y+im.height+2],outline=(150,120,70),width=3)
    pg.paste(im,(x,y))
    yy=1070
    for ln in lines:
        d.text((60,yy),"•  "+ln,font=F(SAN,27),fill=(50,40,32),anchor='lm'); yy+=44
    fn=f'page{i}.png'; pg.save(fn); outs.append(fn)
imgs=[Image.open(f) for f in outs]
imgs[0].save('ui_pages.pdf',save_all=True,append_images=imgs[1:],resolution=144)
print('ok')
