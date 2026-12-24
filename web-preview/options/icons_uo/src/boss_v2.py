import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_icons as M

def e_boss2():
    return '''
    <g filter="url(#emb)" stroke="#160505" stroke-width="3.5" stroke-linejoin="round">
      <!-- side horns sweeping up -->
      <path d="M78,104 C46,100 30,74 40,46 C48,70 64,80 84,82 Z" fill="url(#canvas)"/>
      <path d="M178,104 C210,100 226,74 216,46 C208,70 192,80 172,82 Z" fill="url(#canvas)"/>
      <!-- crown spikes -->
      <path d="M128,18 L140,64 L116,64 Z" fill="url(#silver)"/>
      <path d="M96,34 L108,70 L86,74 Z" fill="url(#silver)"/>
      <path d="M160,34 L170,74 L148,70 Z" fill="url(#silver)"/>
      <!-- head -->
      <path d="M128,56 C94,56 74,80 74,112 L74,150 L90,160 L96,184 L110,172 L128,200 L146,172 L160,184 L166,160 L182,150 L182,112 C182,80 162,56 128,56 Z" fill="url(#iron)"/>
      <path d="M128,58 L128,96" stroke="#e3e8ee" stroke-width="5" stroke-linecap="round"/>
      <!-- brow ridges -->
      <path d="M82,100 L116,112 L116,122 L82,114 Z" fill="#2a3038" stroke-width="2.5"/>
      <path d="M174,100 L140,112 L140,122 L174,114 Z" fill="#2a3038" stroke-width="2.5"/>
      <!-- glowing eyes -->
      <path d="M86,118 L114,124 L88,130 Z" fill="#ff4030" stroke="#5a0804" stroke-width="2"/>
      <path d="M170,118 L142,124 L168,130 Z" fill="#ff4030" stroke="#5a0804" stroke-width="2"/>
      <!-- snout / nasal ridge -->
      <path d="M128,124 L120,150 L136,150 Z" fill="#3a414b" stroke-width="2.5"/>
      <path d="M112,152 L144,152" stroke="#1a1f25" stroke-width="3"/>
      <!-- cheek plates -->
      <path d="M78,126 L96,134 L92,152 L78,146 Z" fill="#5a636f" stroke-width="2.5"/>
      <path d="M178,126 L160,134 L164,152 L178,146 Z" fill="#5a636f" stroke-width="2.5"/>
      <!-- gold brow band -->
      <path d="M76,92 C92,84 164,84 180,92" fill="none" stroke="url(#gold)" stroke-width="6"/>
    </g>'''

M.EMBLEMS["boss"] = e_boss2
svg = M.badge("boss", "banner")
open(os.path.join(M.OUT, "boss_banner_v2.svg"), "w").write(svg)
M.render(svg, os.path.join(M.OUT, "boss_banner_v2.png"))

from PIL import Image
O="/workspace/mumei-prototype/web-preview/options/"
a=Image.open(O+"icons_emblem/badge_boss_dragon_close.png").convert("RGBA").resize((280,280))
b=Image.open(os.path.join(M.OUT,"boss_banner_v2.png")).convert("RGBA").resize((280,280))
c=Image.open(os.path.join(M.OUT,"boss_banner.png")).convert("RGBA").resize((280,280))
bg=Image.new("RGBA",(880,300),(60,55,50,255))
bg.paste(a,(10,10),a); bg.paste(c,(300,10),c); bg.paste(b,(590,10),b)
bg.save("/workspace/uo_restyle/boss_v2.png")
print("ok")
