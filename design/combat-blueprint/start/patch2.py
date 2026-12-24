s=open('title.py').read()
s=s.replace('ornament_line(d,660,1260,410)\ntext(d,(960,440),"中世紀冒險",f(SAN,24),MUTED,anchor=\'mm\',shadow=False)\ntag(d,1110,440,"建議")','ornament_line(d,660,1260,425)')
s=s.replace('# footer note (mockup annotation)\ntext(d,(960,1010),"開始遊戲後揀一名新兵，再進入世界地圖",f(SAN,22),(200,186,160),anchor=\'mm\')\n','')
open('title.py','w').write(s)
