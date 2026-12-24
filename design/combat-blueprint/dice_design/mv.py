s=open('mkdocx.py').read()
start=s.index('ch(L,"三、裝備能力點樣俾重擲")')
end=s.index('ch(R,"四、回合流程')
block=s[start:end]
s=s[:start]+s[end:]
blk=block.replace('ch(L','ch(R').replace('cb(L','cb(R')
anchor='cnote(R,"符號同每面數量都係建議；職業技能骰嘅效果未定。")'+chr(10)
assert anchor in s
s=s.replace(anchor,anchor+chr(10)+blk)
open('mkdocx.py','w').write(s)
