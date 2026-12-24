from docx import Document
from docx.shared import Pt, Mm, RGBColor, Cm
from docx.enum.section import WD_ORIENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.oxml.parser import parse_xml
from docx.oxml.ns import nsdecls

doc=Document()
sec=doc.sections[0]
sec.orientation=WD_ORIENT.LANDSCAPE
sec.page_width=Mm(297); sec.page_height=Mm(210)
for m in ('left_margin','right_margin'): setattr(sec,m,Mm(14))
sec.top_margin=Mm(9); sec.bottom_margin=Mm(8)

RED=RGBColor(0x8a,0x2a,0x2a); DARK=RGBColor(0x5c,0x1e,0x1e)
def font(run,name,size,bold=False,color=None):
    run.font.name=name; run.font.size=Pt(size); run.bold=bold
    rpr=run._element.get_or_add_rPr(); rf=rpr.find(qn('w:rFonts'))
    if rf is None:
        rf=OxmlElement('w:rFonts'); rpr.append(rf)
    for a in ('w:ascii','w:hAnsi','w:eastAsia','w:cs'): rf.set(qn(a),name)
    if color: run.font.color.rgb=color
SANS="Noto Sans CJK HK"; SERIF="Noto Serif CJK HK"
st=doc.styles['Normal']; st.font.name=SANS; st.font.size=Pt(10.5)
st.element.rPr.rFonts.set(qn('w:eastAsia'),SANS)
st.paragraph_format.space_after=Pt(1); st.paragraph_format.space_before=Pt(0)

def para(text=None,size=10.5,bold=False,color=None,font_=SANS,before=0,after=1,align=None):
    p=doc.add_paragraph(); p.paragraph_format.space_before=Pt(before); p.paragraph_format.space_after=Pt(after)
    if align: p.alignment=align
    if text: font(p.add_run(text),font_,size,bold,color)
    return p

def rich(p,parts,size=10.5):
    # parts: list of (text, kind) kind None | 'tag'
    for t,k in parts:
        r=p.add_run(t)
        if k=='tag': font(r,SANS,size,True,RED)
        else: font(r,SANS,size)
    return p

def bullet(parts,size=10.5):
    p=doc.add_paragraph(style='List Bullet'); p.paragraph_format.space_after=Pt(1); p.paragraph_format.space_before=Pt(0)
    if isinstance(parts,str): parts=[(parts,None)]
    return rich(p,parts,size)

def heading(t):
    p=para(t,13.5,True,DARK,SERIF,before=7,after=2)
    ppr=p._p.get_or_add_pPr(); b=OxmlElement('w:pBdr'); bt=OxmlElement('w:bottom')
    for k,v in (('val','single'),('sz','8'),('space','1'),('color','B08A3C')): bt.set(qn('w:'+k),v)
    b.append(bt); ppr.append(b)
    return p

def shade(cell,hexcol):
    tcpr=cell._tc.get_or_add_tcPr(); s=OxmlElement('w:shd')
    s.set(qn('w:val'),'clear'); s.set(qn('w:color'),'auto'); s.set(qn('w:fill'),hexcol); tcpr.append(s)

def borders(tbl,color='A08858'):
    tblpr=tbl._tbl.tblPr; b=OxmlElement('w:tblBorders')
    for e in ('top','left','bottom','right','insideH','insideV'):
        el=OxmlElement('w:'+e)
        for k,v in (('val','single'),('sz','6'),('space','0'),('color',color)): el.set(qn('w:'+k),v)
        b.append(el)
    tblpr.append(b)

def noborders(tbl):
    tblpr=tbl._tbl.tblPr; b=OxmlElement('w:tblBorders')
    for e in ('top','left','bottom','right','insideH','insideV'):
        el=OxmlElement('w:'+e); el.set(qn('w:val'),'nil'); b.append(el)
    tblpr.append(b)

def cell_text(cell,text,bold=False,color=None,size=10.5,clear=True):
    p=cell.paragraphs[0]; p.paragraph_format.space_after=Pt(1); p.paragraph_format.space_before=Pt(1)
    font(p.add_run(text),SANS,size,bold,color)
    return p

def table(rows,widths):
    t=doc.add_table(rows=len(rows),cols=len(rows[0])); borders(t)
    for i,row in enumerate(rows):
        for j,val in enumerate(row):
            c=t.cell(i,j); c.width=Mm(widths[j])
            if i==0:
                shade(c,'5C1E1E'); cell_text(c,val,True,RGBColor(0xF4,0xEA,0xD2))
            else:
                if i%2==0: shade(c,'FAF4E6')
                cell_text(c,val)
    for row in t.rows:
        for j,c in enumerate(row.cells): c.width=Mm(widths[j])
    return t

para("《無銘之途》擲骰設計（建議稿）",24,True,DARK,SERIF,after=2)
para("擲骰手法參考《奇妙探險隊》　·　擲骰子數同有冇重擲都睇裝備能力　·　2026-12-24",10.5,False,RGBColor(0x6a,0x5a,0x44),after=4)
lt=doc.add_table(rows=1,cols=1); borders(lt,'B08A3C'); c=lt.cell(0,0); shade(c,'F4EAD2')
p=c.paragraphs[0]
font(p.add_run("點樣睇呢份設計："),SANS,10.5,True)
font(p.add_run("冇標示嘅係你已經決定嘅規則。標 "),SANS,10.5)
font(p.add_run("建議"),SANS,10.5,True,RED)
font(p.add_run(" 嘅係我提出嘅做法，標 "),SANS,10.5)
font(p.add_run("例子"),SANS,10.5,True,RED)
font(p.add_run(" 嘅係示意數值或者示意內容，兩樣都未定，等你決定。"),SANS,10.5)

lay=doc.add_table(rows=1,cols=2); noborders(lay)
L,R=lay.cell(0,0),lay.cell(0,1)
L.width=Mm(136); R.width=Mm(133)
# helper to add into a cell
def ch(cell,t):
    p=cell.add_paragraph(); p.paragraph_format.space_before=Pt(7); p.paragraph_format.space_after=Pt(2)
    font(p.add_run(t),SERIF,13.5,True,DARK)
    ppr=p._p.get_or_add_pPr(); b=OxmlElement('w:pBdr'); bt=OxmlElement('w:bottom')
    for k,v in (('val','single'),('sz','8'),('space','1'),('color','B08A3C')): bt.set(qn('w:'+k),v)
    b.append(bt); ppr.append(b)
def cb(cell,parts):
    p=cell.add_paragraph(style='List Bullet'); p.paragraph_format.space_after=Pt(1); p.paragraph_format.space_before=Pt(0)
    if isinstance(parts,str): parts=[(parts,None)]
    rich(p,parts)
def ctab(cell,rows,widths):
    t=cell.add_table(rows=len(rows),cols=len(rows[0])); borders(t)
    for i,row in enumerate(rows):
        for j,val in enumerate(row):
            c=t.cell(i,j); c.width=Mm(widths[j])
            if i==0: shade(c,'5C1E1E'); cell_text(c,val,True,RGBColor(0xF4,0xEA,0xD2))
            else:
                if i%2==0: shade(c,'FAF4E6')
                cell_text(c,val)
    t.autofit=False
    t._tbl.tblPr.append(parse_xml('<w:tblW %s w:w="%d" w:type="dxa"/>'%(nsdecls('w'), sum(widths)*56.7)))
    grid=t._tbl.find(qn('w:tblGrid'))
    if grid is not None:
        for gc,wd in zip(grid.findall(qn('w:gridCol')),widths): gc.set(qn('w:w'),str(int(wd*56.7)))
    lay_=OxmlElement('w:tblLayout'); lay_.set(qn('w:type'),'fixed'); t._tbl.tblPr.append(lay_)
    return t
def cnote(cell,t):
    p=cell.add_paragraph(); p.paragraph_format.space_before=Pt(2)
    font(p.add_run(t),SANS,9.5,False,RGBColor(0x6a,0x5a,0x44))

# remove default empty first paragraph in cells
for c in (L,R):
    c.paragraphs[0]._element.getparent().remove(c.paragraphs[0]._element)

ch(L,"一、你已決定嘅規則")
for t in ["擲骰用《奇妙探險隊》嘅手法：骰面係行動符號，唔係點數；一次擲晒全部骰；留低想要嘅骰，重擲其餘；擲出嚟嘅骰組成組合，發動行動；組合可以係一粒或者幾粒；一回合可以發動組合，然後結束回合。",
 "擲幾多粒骰，取決於裝備能力。",
 "有冇得重擲，都係睇裝備能力。",
 "骰子分三種：每個職業都有嘅基礎骰、跟裝備欄而家裝住嘅武器變嘅武器骰、職業專屬嘅技能骰。",
 "攻擊時睇武器同身上 buff，決定骰子數量，同埋傷害或防禦。",
 "玩家可以揀攻擊敵人邊個部位。",
 "擲骰畫面用彈出視窗，喺下面一半中間。"]:
    cb(L,t)
ch(L,"二、裝備能力點樣俾骰")
cb(L,"每回合開始，按裝備欄而家嘅裝備同身上 buff 組成骰池，然後一次擲晒。")
cb(L,[("例子","tag"),("：基礎骰 2 粒（每個職業都有）。",None)])
cb(L,[("例子","tag"),("：裝備欄每件武器加武器骰，長劍 +1 粒、匕首 +1 粒。",None)])
cb(L,[("例子","tag"),("：裝備欄放入職業道具、進化成職業之後，加職業技能骰 1 粒。",None)])
cb(L,"身上 buff 都會影響骰子數量（你已定），點樣加減未定。")
cb(L,"圖中例子：2 + 1 + 1 + 1 = 共 5 粒。")
ch(L,"三、裝備能力點樣俾重擲")
cb(L,[("建議","tag"),("：每回合第一次擲骰一定有，唔計做重擲。",None)])
cb(L,[("建議","tag"),("：之後可唔可以重擲、可以重擲幾多次，由裝備能力提供。冇任何裝備提供重擲，就只擲一次。",None)])
cb(L,[("例子","tag"),("：匕首嘅能力俾 1 次重擲。",None)])
cb(L,[("建議","tag"),("：重擲時，留低嘅骰唔會再擲，只擲其餘骰仔。",None)])

ch(R,"四、回合流程（《奇妙探險隊》手法）")
for parts in ["1. 你的回合開始，下面一半中間彈出「擲骰 · 組合」。",
 "2. 按裝備能力同 buff 組成骰池，一次擲晒全部骰。",
 [("3. 留低想要嘅骰。",None),("建議","tag"),("：撳骰仔放入「保留區」。",None)],
 "4. 如果裝備有提供重擲，而且仲有次數，可以重擲其餘骰仔。",
 [("5. 右邊列出而家可以組成嘅組合。",None),("建議","tag"),("：撳組合名發動。",None)],
 "6. 組合可以係一粒或者幾粒骰。用咗嘅骰離開，其餘骰仔可以繼續組合。",
 [("7. 攻擊組合要揀敵人部位。",None),("建議","tag"),("：喺發動攻擊組合嗰陣揀。",None)],
 "8. 骰仔用晒或者唔想再做，撳「結束回合」。"]:
    cb(R,parts)
ch(R,"五、骰面符號（建議）")
ctab(R,[["骰子","六個骰面（建議）"],
 ["基礎骰","劍 ×2、盾 ×2、回復 ×1、空白 ×1"],
 ["武器骰：長劍（例子）","重擊 ×2、劍 ×1、盾 ×1、空白 ×2"],
 ["武器骰：匕首（例子）","突刺 ×3、劍 ×1、空白 ×2"],
 ["職業技能骰","技能 ×2、旗幟 ×1、空白 ×3"]],[44,84])
cnote(R,"符號同每面數量都係建議；職業技能骰嘅效果未定。")



lay2=doc.add_table(rows=1,cols=2); noborders(lay2)
P,Q=lay2.cell(0,0),lay2.cell(0,1)
P.width=Mm(172); Q.width=Mm(97)
for c in (P,Q):
    c.paragraphs[0]._element.getparent().remove(c.paragraphs[0]._element)
def cp(cell,t,size=10.5,bold=False,color=None,before=0):
    p=cell.add_paragraph(); p.paragraph_format.space_before=Pt(before)
    font(p.add_run(t),SANS,size,False,color)
ch(P,"六、組合表（建議）")
ctab(P,[["組合","需要嘅骰面","效果（建議）"],
 ["攻擊","劍 ×1","攻擊揀定嘅部位"],
 ["連擊","劍 ×2","較強嘅攻擊"],
 ["防禦","盾 ×1","防禦"],
 ["堅守","盾 ×2","較強嘅防禦"],
 ["回復","回復 ×1","回復生命"],
 ["重擊","長劍「重擊」×1","長劍攻擊"],
 ["突刺","匕首「突刺」×1","匕首攻擊"],
 ["貫刺","劍 ×1 ＋ 匕首「突刺」×1","例子：傷害較高嘅攻擊"],
 ["職業技能","「技能」×1","效果未定"]],[24,60,66])
cp(P,"傷害同防禦數值未定，所以冇寫具體數字。",9.5,False,RGBColor(0x6a,0x5a,0x44),before=2)

ch(Q,"七、未解決問題")
for t in ["每件裝備實際加幾多粒骰；身上 buff 點樣加減骰數。",
 "邊件裝備提供重擲、提供幾多次。",
 "留低骰仔嘅做法：用「保留區」，定係好似《奇妙探險隊》咁撳骰仔鎖定。",
 "揀敵人部位係喺組合之前定之後。",
 "職業技能骰同職業技能組合嘅效果；進化職業之後骰子點變。",
 "斷手之後，嗰隻手嘅武器同骰子點處理。",
 "原型舊骰面（移動、轉身等）保留幾多。"]:
    cb(Q,t)

def imgpage(title,img,cap):
    doc.add_page_break()
    para(title,18,True,DARK,SERIF,after=4)
    p=doc.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after=Pt(3)
    p.add_run().add_picture(img,width=Mm(262))
    para(cap,10.5,False,RGBColor(0x3a,0x30,0x28))

imgpage("界面圖 1：擲骰之後，列出可用組合","mock1.png",
 "沿用最新下面一半佈局（裝備欄喺左、背包喺右，冇骰仔欄），上半部打鬥畫面冇改。「擲骰 · 組合」彈出視窗喺下面一半中間。左邊「擲骰區」係今次擲出嚟嘅骰，中間「保留區」（建議）放留低嘅骰，右邊列出可用組合（建議）。下面寫明骰仔來源（例子）同重擲（建議：由裝備能力提供，例子：匕首俾 1 次）。")
imgpage("界面圖 2：揀咗組合，揀攻擊部位","mock2.png",
 "揀咗「貫刺」（建議組合：基礎骰嘅劍 ＋ 匕首嘅突刺），兩粒骰用金色框同編號標示。右邊變成已揀組合，下面揀攻擊部位（建議：發動攻擊組合嗰陣揀），例子揀咗「右手」。撳「發動『貫刺』」就攻擊，撳「取消」返去揀組合。")
tblpr_done=False
for t in doc.tables:
    pass
def compact(t):
    tblpr=t._tbl.tblPr; m=OxmlElement('w:tblCellMar')
    for e,v in (('top','20'),('bottom','20'),('left','80'),('right','80')):
        el=OxmlElement('w:'+e); el.set(qn('w:w'),v); el.set(qn('w:type'),'dxa'); m.append(el)
    tblpr.append(m)
for t in doc.tables:
    compact(t)
    for row in t.rows:
        for c in row.cells:
            for nt in c.tables: compact(nt)
doc.save('spec.docx')
print('saved')
