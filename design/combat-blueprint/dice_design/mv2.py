s=open('mkdocx.py').read()
# move section 3 back to left column end
start=s.index('ch(R,"三、裝備能力點樣俾重擲")')
blk=s[start:]
end=blk.index(chr(10)+chr(10))
block=blk[:end+1]
s=s[:start]+blk[end+1:]
block=block.replace('ch(R','ch(L').replace('cb(R','cb(L')
anchor='ch(R,"四、回合流程'
i=s.index(anchor)
s=s[:i]+block+chr(10)+s[i:]
# side-by-side combo table and open questions
a=s.index('heading("六、組合表（建議）")')
b=s.index('def imgpage')
tail=s[b:]
mid=s[a:b]
mid=mid.replace('heading(','ch(Q,').replace('table(','ctab(Q,').replace('para(','cp(Q,').replace('bullet(','cb(Q,')
mid=mid.replace('table([["組合"','ctab(Q,[["組合"')
new = '''lay2=doc.add_table(rows=1,cols=2); noborders(lay2)
P,Q=lay2.cell(0,0),lay2.cell(0,1)
P.width=Mm(160); Q.width=Mm(109)
for c in (P,Q):
    c.paragraphs[0]._element.getparent().remove(c.paragraphs[0]._element)
def cp(cell,t,size=10.5,color=None,before=0):
    p=cell.add_paragraph(); p.paragraph_format.space_before=Pt(before)
    font(p.add_run(t),SANS,size,False,color)
''' + mid.replace('ctab(Q,','ctab(P,').replace('ch(Q,"六、','ch(P,"六、').replace('cp(Q,','cp(P,')
s=s[:a]+new+tail
open('mkdocx.py','w').write(s)
