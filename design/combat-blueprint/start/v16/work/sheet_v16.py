
from PIL import Image, ImageDraw, ImageFont
ROOT='/workspace/mumei-combat-blueprint/start/v16'
FONT='/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'
def font(sz): return ImageFont.truetype(FONT, sz, index=3)
W,H=2880,1700
im=Image.new('RGB',(W,H),(22,26,34))
d=ImageDraw.Draw(im)
d.text((W//2,60),'無銘之途　開始流程　v16',font=font(60),fill=(235,225,200),anchor='mm')
pages=[('01_title_start_v16.png','一、開始畫面（維持 v15 不變）'),
       ('02_load_game_v16.png','二、載入遊戲（存檔頭像：布頭套、黑面具白眼）'),
       ('03_settings_v16.png','三、設定（維持 v15 不變）'),
       ('04_identity_v16.png','四、人物身份（身份摘要：布頭套日本角色；出身地卡片只有文字）'),
       ('05_appearance_v16.png','五、樣貌（日本角色：藍色布頭套、黑面具白眼）'),
       ('06_banner_v16.png','六、旗幟（維持 v15 不變）')]
tw,th=880,495
gx=(W-3*tw)//4
for i,(f,lab) in enumerate(pages):
    r,c=divmod(i,3)
    x=gx+c*(tw+gx); y=130+r*(th+110)
    p=Image.open(f'{ROOT}/{f}').convert('RGB').resize((tw,th),Image.LANCZOS)
    im.paste(p,(x,y))
    d.rectangle((x-2,y-2,x+tw+1,y+th+1),outline=(170,135,75),width=3)
    sz=38
    while d.textlength(lab,font=font(sz))>tw+gx-20 and sz>20: sz-=1
    d.text((x+tw//2,y+th+45),lab,font=font(sz),fill=(230,220,195),anchor='mm')
im.save(f'{ROOT}/v16_sheet.png')
print('sheet ok')
