import os, subprocess, base64, math
OUT = os.path.dirname(os.path.abspath(__file__))

DEFS = '''<defs>
  <linearGradient id="gold" x1="0" y1="0" x2="0.35" y2="1">
    <stop offset="0" stop-color="#fff4c4"/><stop offset="0.18" stop-color="#f2d27a"/>
    <stop offset="0.42" stop-color="#c79a3c"/><stop offset="0.62" stop-color="#8a6420"/>
    <stop offset="0.82" stop-color="#e6c063"/><stop offset="1" stop-color="#6e4d16"/>
  </linearGradient>
  <linearGradient id="silver" x1="0" y1="0" x2="1" y2="0.3">
    <stop offset="0" stop-color="#ffffff"/><stop offset="0.45" stop-color="#d6dde6"/><stop offset="0.7" stop-color="#8d99a8"/><stop offset="1" stop-color="#eef2f6"/>
  </linearGradient>
  <linearGradient id="iron" x1="0" y1="0" x2="0.6" y2="1">
    <stop offset="0" stop-color="#c9d0d8"/><stop offset="0.5" stop-color="#7d8794"/><stop offset="1" stop-color="#3e454f"/>
  </linearGradient>
  <linearGradient id="wood" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#b5793c"/><stop offset="0.5" stop-color="#7d4c22"/><stop offset="1" stop-color="#4a2a10"/>
  </linearGradient>
  <radialGradient id="fire" cx="0.5" cy="0.75" r="0.7">
    <stop offset="0" stop-color="#fff6b0"/><stop offset="0.35" stop-color="#ffc23a"/><stop offset="0.7" stop-color="#f26a1b"/><stop offset="1" stop-color="#b3260d"/>
  </radialGradient>
  <radialGradient id="glass" cx="0.38" cy="0.35" r="0.75">
    <stop offset="0" stop-color="#d8fbff"/><stop offset="0.3" stop-color="#4fc3e8"/><stop offset="0.75" stop-color="#1d6fa8"/><stop offset="1" stop-color="#0d3a66"/>
  </radialGradient>
  <radialGradient id="spark" cx="0.5" cy="0.5" r="0.5">
    <stop offset="0" stop-color="#ffffff"/><stop offset="0.4" stop-color="#fff1a8"/><stop offset="1" stop-color="#e0a92e"/>
  </radialGradient>
  <linearGradient id="canvas" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#f6ecd2"/><stop offset="1" stop-color="#cdbb92"/>
  </linearGradient>
  <linearGradient id="shine" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#ffffff" stop-opacity="0.22"/><stop offset="0.5" stop-color="#ffffff" stop-opacity="0.03"/><stop offset="1" stop-color="#000000" stop-opacity="0.25"/>
  </linearGradient>
  <filter id="emb" x="-20%" y="-20%" width="140%" height="140%">
    <feDropShadow dx="0" dy="3" stdDeviation="2.5" flood-color="#000" flood-opacity="0.65"/>
  </filter>
</defs>'''

SHIELD = "M34,10 L222,10 L246,34 L246,128 C246,186 206,222 128,248 C50,222 10,186 10,128 L10,34 Z"
BANNER = "M12,8 L244,8 L244,140 C244,190 206,224 128,248 C50,224 12,190 12,140 Z"
CRENEL_CUTS = "M40,8 L40,26 L62,26 L62,8 Z M86,8 L86,26 L108,26 L108,8 Z M148,8 L148,26 L170,26 L170,8 Z M194,8 L194,26 L216,26 L216,8 Z"

FIELDS = {
  "start":  ("#2f5f9e", "#14294d"),
  "battle": ("#a3252c", "#4a0e14"),
  "elite":  ("#5b3a86", "#24143c"),
  "chest":  ("#2f6a45", "#12301f"),
  "shop":   ("#1f6f78", "#0c3036"),
  "rest":   ("#8a4a1e", "#3a1c0a"),
  "event":  ("#3a3f8f", "#161845"),
  "unknown":("#3a3f48", "#1b1e24"),
  "boss":   ("#3a1418", "#120608"),
}

def field_grad(name):
    a, b = FIELDS[name]
    return f'<radialGradient id="fld_{name}" cx="0.5" cy="0.38" r="0.75"><stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></radialGradient>'

def e_start():
    return '''
    <g filter="url(#emb)" stroke="#2a1c0c" stroke-width="3" stroke-linejoin="round">
      <path d="M128,56 L128,36" stroke="#6b4a22" stroke-width="5"/>
      <path d="M128,36 L160,44 L128,54 Z" fill="#b3261e" stroke="#4a0e0a" stroke-width="2"/>
      <path d="M128,56 L52,196 L204,196 Z" fill="url(#canvas)"/>
      <path d="M128,56 L128,196 L204,196 Z" fill="#000" opacity="0.13" stroke="none"/>
      <path d="M128,112 L100,196 L156,196 Z" fill="#3a2614"/>
      <path d="M44,200 L212,200" stroke="#6b4a22" stroke-width="6" stroke-linecap="round"/>
    </g>'''

def sword(rot):
    return f'''<g transform="rotate({rot} 128 126)">
      <path d="M128,40 L138,56 L136,150 L120,150 L118,56 Z" fill="url(#silver)" stroke="#2b3138" stroke-width="3" stroke-linejoin="round"/>
      <path d="M128,52 L128,146" stroke="#7d8794" stroke-width="2"/>
      <path d="M98,150 L158,150 L158,160 L98,160 Z" fill="url(#gold)" stroke="#3a2608" stroke-width="3" stroke-linejoin="round"/>
      <path d="M122,160 L134,160 L134,192 L122,192 Z" fill="#5a3418" stroke="#2a1608" stroke-width="2.5"/>
      <circle cx="128" cy="198" r="8" fill="url(#gold)" stroke="#3a2608" stroke-width="3"/>
    </g>'''
def e_battle():
    return f'<g filter="url(#emb)">{sword(-40)}{sword(40)}</g>'

def e_elite():
    return '''
    <g filter="url(#emb)" stroke="#231a10" stroke-width="3" stroke-linejoin="round">
      <path d="M78,92 C50,80 40,50 50,30 C58,52 74,62 92,66 Z" fill="url(#canvas)"/>
      <path d="M178,92 C206,80 216,50 206,30 C198,52 182,62 164,66 Z" fill="url(#canvas)"/>
      <path d="M128,44 C92,44 72,70 72,104 L72,160 C72,184 96,200 128,200 C160,200 184,184 184,160 L184,104 C184,70 164,44 128,44 Z" fill="url(#iron)"/>
      <path d="M128,44 L128,200" stroke="url(#gold)" stroke-width="7"/>
      <path d="M76,104 L180,104 L180,124 L76,124 Z" fill="#1a1d22"/>
      <path d="M76,104 L180,104" stroke="url(#gold)" stroke-width="4"/>
      <path d="M84,150 L172,150" stroke="#2a3038" stroke-width="2.5"/>
      <path d="M84,166 L172,166" stroke="#2a3038" stroke-width="2.5"/>
      <path d="M84,182 L172,182" stroke="#2a3038" stroke-width="2.5"/>
      <path d="M72,92 L184,92" stroke="url(#gold)" stroke-width="5"/>
    </g>'''

def e_chest():
    return '''
    <g filter="url(#emb)" stroke="#2a1608" stroke-width="3" stroke-linejoin="round">
      <path d="M56,108 C56,70 200,70 200,108 L200,120 L56,120 Z" fill="url(#wood)"/>
      <path d="M56,120 L200,120 L200,196 L56,196 Z" fill="url(#wood)"/>
      <path d="M76,76 L76,196 M180,76 L180,196" stroke="url(#gold)" stroke-width="9"/>
      <path d="M50,150 L206,150" stroke="url(#gold)" stroke-width="7"/>
      <path d="M114,138 L142,138 L142,170 L114,170 Z" fill="url(#gold)" stroke="#3a2608" stroke-width="3"/>
      <circle cx="128" cy="151" r="4.5" fill="#2a1608" stroke="none"/>
      <path d="M128,154 L128,164" stroke="#2a1608" stroke-width="3.5"/>
      <path d="M64,92 C90,80 166,80 192,92" stroke="#d9a066" stroke-width="3" fill="none" opacity="0.6"/>
    </g>'''

def e_shop():
    return '''
    <g filter="url(#emb)" stroke="#1a1208" stroke-width="3" stroke-linejoin="round">
      <path d="M114,52 L142,52 L142,92 C142,100 186,104 186,140 L186,190 C186,202 176,208 164,208 L92,208 C80,208 70,202 70,190 L70,140 C70,104 114,100 114,92 Z" fill="url(#glass)"/>
      <path d="M71,150 L185,150 L185,190 C185,202 176,207 164,207 L92,207 C80,207 71,202 71,190 Z" fill="#c8232c" stroke="none" opacity="0.9"/>
      <path d="M70,150 L186,150" stroke="#f0d27a" stroke-width="3"/>
      <path d="M86,126 C84,150 84,170 88,186" stroke="#ffffff" stroke-width="6" fill="none" opacity="0.55" stroke-linecap="round"/>
      <path d="M106,36 L150,36 L150,54 L106,54 Z" fill="#a06a32"/>
    </g>'''

def e_rest():
    return '''
    <g filter="url(#emb)" stroke="#2a1608" stroke-width="3" stroke-linejoin="round">
      <path d="M62,176 L194,206 M194,176 L62,206" stroke="#6b4220" stroke-width="14" stroke-linecap="round"/>
      <path d="M62,176 L194,206 M194,176 L62,206" stroke="#a06a36" stroke-width="6" stroke-linecap="round"/>
      <path d="M128,44 C150,80 176,96 172,136 C170,166 150,184 128,184 C106,184 86,166 84,136 C82,108 100,96 104,70 C112,86 118,90 120,84 C124,72 124,58 128,44 Z" fill="url(#fire)"/>
      <path d="M128,98 C140,118 150,128 148,148 C146,164 138,172 128,172 C118,172 110,164 108,148 C107,134 116,126 120,112 C123,120 126,118 128,98 Z" fill="#fff3b0" stroke="#e0a020" stroke-width="2"/>
    </g>'''

def star(cx, cy, r, ri):
    pts = []
    for i in range(8):
        a = -math.pi/2 + i*math.pi/4
        rr = r if i % 2 == 0 else ri
        pts.append(f"{cx + rr*math.cos(a):.1f},{cy + rr*math.sin(a):.1f}")
    return "M" + " L".join(pts) + " Z"
def e_event():
    return f'''
    <g filter="url(#emb)" stroke="#5a3c08" stroke-width="3" stroke-linejoin="round">
      <path d="{star(128, 124, 82, 20)}" fill="url(#spark)"/>
      <path d="{star(190, 70, 26, 7)}" fill="url(#spark)" stroke-width="2.5"/>
      <path d="{star(70, 184, 20, 5)}" fill="url(#spark)" stroke-width="2.5"/>
    </g>'''

def e_unknown():
    return '''
    <g filter="url(#emb)">
      <text x="128" y="176" text-anchor="middle" font-family="Noto Serif CJK TC, Noto Sans CJK TC, serif" font-weight="900" font-size="150" fill="url(#gold)" stroke="#3a2608" stroke-width="5" paint-order="stroke">?</text>
    </g>'''

def e_boss():
    return '''
    <g filter="url(#emb)" stroke="#1a0606" stroke-width="3" stroke-linejoin="round">
      <path d="M128,18 L140,70 L116,70 Z" fill="url(#silver)"/>
      <path d="M92,40 L104,80 L82,84 Z" fill="url(#silver)"/>
      <path d="M164,40 L174,84 L152,80 Z" fill="url(#silver)"/>
      <path d="M70,96 C40,90 30,62 44,44 C46,68 60,78 80,80 Z" fill="url(#silver)"/>
      <path d="M186,96 C216,90 226,62 212,44 C210,68 196,78 176,80 Z" fill="url(#silver)"/>
      <path d="M128,62 C92,62 74,86 74,116 L70,160 L92,150 L100,186 L116,168 L128,196 L140,168 L156,186 L164,150 L186,160 L182,116 C182,86 164,62 128,62 Z" fill="url(#iron)"/>
      <path d="M128,62 L128,120" stroke="#c9d0d8" stroke-width="4"/>
      <path d="M80,112 L176,112 L172,132 L84,132 Z" fill="#120608"/>
      <path d="M92,118 L116,124 L94,128 Z" fill="#ff3a2a" stroke="none"/>
      <path d="M164,118 L140,124 L162,128 Z" fill="#ff3a2a" stroke="none"/>
      <path d="M100,150 L108,166 L116,150 L124,168 L132,150 L140,168 L148,150 L156,166" fill="none" stroke="#e8ecf0" stroke-width="3"/>
      <path d="M74,104 C90,92 166,92 182,104" fill="none" stroke="url(#gold)" stroke-width="5"/>
    </g>'''

EMBLEMS = dict(start=e_start, battle=e_battle, elite=e_elite, chest=e_chest, shop=e_shop, rest=e_rest, event=e_event, unknown=e_unknown, boss=e_boss)

def badge(name, shape="banner"):
    unknown = name == "unknown"
    banner = shape == "banner" and not unknown
    if banner:
        outer_path = BANNER
        clip = f'<path d="{BANNER} {CRENEL_CUTS}" fill-rule="evenodd"/>'
        field_clip = '<path d="M22,32 L234,32 L234,138 C234,184 200,216 128,238 C56,216 22,184 22,138 Z"/>'
        inner_line = '<path d="M24,36 L232,36 L232,138 C232,182 198,213 128,236 C58,213 24,182 24,138 Z" fill="none" stroke="#3a2608" stroke-width="3" opacity="0.8"/>'
    else:
        outer_path = SHIELD
        clip = f'<path d="{SHIELD}"/>'
        field_clip = '<path d="M40,22 L216,22 L234,40 L234,127 C234,178 198,211 128,235 C58,211 22,178 22,127 L22,40 Z"/>'
        inner_line = '<path d="M40,22 L216,22 L234,40 L234,127 C234,178 198,211 128,235 C58,211 22,178 22,127 L22,40 Z" fill="none" stroke="#3a2608" stroke-width="3" opacity="0.8"/>'
    cid = f"c_{name}_{shape}"
    s = '<svg xmlns="http://www.w3.org/2000/svg" width="1024" height="1024" viewBox="0 0 256 256">'
    s += DEFS.replace('</defs>', field_grad(name) + f'<clipPath id="{cid}">{field_clip}</clipPath></defs>')
    if unknown:
        s += '<path d="' + SHIELD + '" fill="url(#fld_unknown)"/>'
        s += '<path d="' + SHIELD + '" fill="none" stroke="#2a1c06" stroke-width="17"/>'
        s += '<path d="' + SHIELD + '" fill="none" stroke="url(#gold)" stroke-width="11" stroke-dasharray="18 12"/>'
        s += f'<g clip-path="url(#{cid})"><rect width="256" height="256" fill="url(#shine)"/></g>'
    else:
        s += f'{clip[:-2]} fill="url(#gold)"/>'
        s += f'<g clip-path="url(#{cid})"><rect width="256" height="256" fill="url(#fld_{name})"/>'
        s += '<rect width="256" height="256" fill="url(#shine)"/></g>'
        s += inner_line
        s += f'<path d="{outer_path}" fill="none" stroke="#2a1c06" stroke-width="3.5"/>'
        if banner:
            s += f'<path d="{CRENEL_CUTS}" fill="none" stroke="#2a1c06" stroke-width="3"/>'
    emb = EMBLEMS[name]()
    s += f'<g transform="translate(128 128) scale(0.86) translate(-128 -124)">{emb}</g>'
    s += '</svg>'
    return s

def render(svg, path, w=256, h=256):
    html = os.path.join(OUT, "_tmp.html")
    open(html, "w").write(f'<html><body style="margin:0;background:transparent"><img src="data:image/svg+xml;base64,{base64.b64encode(svg.encode()).decode()}" style="width:{w}px;height:{h}px;display:block"></body></html>')
    subprocess.run(["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
                    "--default-background-color=00000000", f"--window-size={w},{h}", f"--screenshot={path}", "file://" + html],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)

if __name__ == "__main__":
    for n in EMBLEMS:
        for shape in (["banner", "shield"] if n != "unknown" else ["shield"]):
            svg = badge(n, shape)
            open(os.path.join(OUT, f"{n}_{shape}.svg"), "w").write(svg)
            render(svg, os.path.join(OUT, f"{n}_{shape}.png"))
    print("done")
