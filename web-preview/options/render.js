
// Shared renderer for map options A/B/C. Design space 1280x720.
// Pictorial icons (no characters) for the option maps; live v5 preview still uses assets/glyph_*.png.
// v4: black-and-white icon set with evil skulls and colourful enamel rings (default).
// ?set=color shows the coloured v4 set (evil skulls, v3 colours, same colourful rings).
const V4SET = new URLSearchParams(location.search).get("set") === "color" ? "icons_v4_color" : "icons_v4_bw";
const ICON = t => V4SET + "/icon_" + t + ".png";
const RING = t => V4SET + "/marker_" + t + ".png";
function renderOption(O){
  const stage = document.getElementById("stage");
  const N = {}; O.nodes.forEach(n=>{ n.r = n.type==="boss" ? 21 : 16; N[n.id]=n; });
  const start = O.nodes.find(n=>n.type==="start");
  const open = new Set(O.edges.filter(e=>e[0]===start.id).map(e=>e[1]));
  // ---- routes ----
  let defs = '<defs>';
  const styles = O.styles;
  for (const k in styles){
    const s = styles[k];
    defs += '<marker id="ah_'+k+'" viewBox="0 0 12 12" refX="9" refY="6" markerWidth="4.2" markerHeight="4.2" orient="auto-start-reverse"><path d="M1,1 L11,6 L1,11 L3.5,6 Z" fill="'+s.color+'" stroke="rgba(0,0,0,.8)" stroke-width="1"/></marker>';
  }
  defs += '</defs>';
  let paths = "";
  O.edges.forEach(e=>{
    const a = N[e[0]], b = N[e[1]], k = e[2] || "main", s = styles[k];
    const dx = b.x-a.x, dy = b.y-a.y, L = Math.hypot(dx,dy);
    const ux = dx/L, uy = dy/L;
    // control point: midpoint + perpendicular bend
    const bend = (e[3]||0);
    const cx = (a.x+b.x)/2 - uy*bend, cy = (a.y+b.y)/2 + ux*bend;
    // trim ends outside markers, accounting for arrow marker length
    function at(t){ const m=1-t; return [m*m*a.x+2*m*t*cx+t*t*b.x, m*m*a.y+2*m*t*cy+t*t*b.y]; }
    const P=[]; for(let i=0;i<=80;i++) P.push(at(i/80));
    let i0=0; while(i0<80 && Math.hypot(P[i0][0]-a.x,P[i0][1]-a.y) < a.r+5) i0++;
    let i1=80; while(i1>0 && Math.hypot(P[i1][0]-b.x,P[i1][1]-b.y) < b.r+6) i1--;
    const seg = P.slice(i0,i1+1);
    // rebuild a quadratic through trimmed ends using the same control point
    const p0=seg[0], p1=seg[seg.length-1];
    const d = 'M'+p0[0].toFixed(1)+','+p0[1].toFixed(1)+' Q'+cx.toFixed(1)+','+cy.toFixed(1)+' '+p1[0].toFixed(1)+','+p1[1].toFixed(1);
    const hot = e[0]===start.id;
    paths += '<path d="'+d+'" fill="none" stroke="rgba(0,0,0,.72)" stroke-width="'+(s.w+3.2)+'" stroke-linecap="round"'+(s.dash?' stroke-dasharray="'+s.dash+'"':'')+'/>';
    paths += '<path d="'+d+'" fill="none" stroke="'+s.color+'" stroke-width="'+s.w+'" stroke-linecap="round" opacity="'+(hot?1:(s.op||0.92))+'"'+(s.dash?' stroke-dasharray="'+s.dash+'"':'')+(s.dots?' stroke-linecap="round"':'')+(hot?' style="filter:drop-shadow(0 0 4px '+s.color+')"':'')+' marker-end="url(#ah_'+k+')"/>';
  });
  let svg = '<svg id="routes" viewBox="0 0 1280 720" preserveAspectRatio="none">'+defs+paths;
  // region names
  (O.regions||[]).forEach(r=>{
    svg += '<text x="'+r.x+'" y="'+r.y+'" text-anchor="middle" font-family="Noto Serif CJK TC, serif" font-weight="700" font-size="'+(r.size||22)+'" fill="'+(r.color||"#e9dcb6")+'" stroke="rgba(0,0,0,.85)" stroke-width="4" paint-order="stroke" letter-spacing="4" opacity=".92">'+r.name+'</text>';
  });
  svg += '</svg>';
  // ---- difficulty badges (skull icons per tier; tier 4 = special purple) ----
  let diff = "";
  (O.difficulty||[]).forEach(b=>{
    const sz = b.tier===4 ? 46 : 34, gap = 1;
    const n = b.tier===4 ? 1 : b.tier;
    let imgs = "";
    for(let i=0;i<n;i++) imgs += '<img src="'+V4SET+'/icon_diff'+b.tier+'.png" alt=""/>';
    diff += '<div class="diff d'+b.tier+'" style="left:'+(b.x/1280*100)+'%;top:'+(b.y/720*100)+'%;--s:'+sz+'px">' + imgs +
      (b.label ? '<span>'+b.label+'</span>' : '') + '</div>';
  });
  // ---- nodes ----
  let html = "";
  O.nodes.forEach(n=>{
    const isStart = n.type==="start";
    let cls = "mnode mk " + n.type;
    if(isStart) cls += " cur"; else if(open.has(n.id)) cls += " open"; else cls += " locked";
    const size = n.type==="boss" ? 58 : 46;
    const lp = n.lp || "b";
    html += '<button class="'+cls+'" style="left:'+(n.x/1280*100)+'%;top:'+(n.y/720*100)+'%;width:'+size+'px;height:'+size+'px;margin:'+(-size/2)+'px 0 0 '+(-size/2)+'px">' +
      '<img class="mk-bg" src="'+RING(n.type)+'" alt=""/>' +
      '<img class="mk-glyph" src="'+ICON(n.type)+'" alt=""/>' +
      '<span class="lbl lp-'+lp+'">'+n.label+'</span></button>';
  });
  const hereTop = start.y - 23 - 8;
  const here = '<div class="here" style="left:'+(start.x/1280*100)+'%;top:'+(hereTop/720*100)+'%">目前位置</div>';
  // legend
  let leg = '<div class="legend"><div class="lt">圖例</div>';
  O.legend.forEach(it=>{
    if(it.line){ const s = styles[it.line];
      leg += '<div class="li"><svg width="46" height="12"><line x1="2" y1="6" x2="36" y2="6" stroke="'+s.color+'" stroke-width="'+s.w+'"'+(s.dash?' stroke-dasharray="'+s.dash+'"':'')+' stroke-linecap="round"/><path d="M36,1 L45,6 L36,11 Z" fill="'+s.color+'"/></svg><span>'+it.text+'</span></div>';
    } else if(it.diff){
      const n = it.diff===4 ? 1 : it.diff;
      let imgs = ""; for(let i=0;i<n;i++) imgs += '<img class="ds" src="'+V4SET+'/icon_diff'+it.diff+'.png"/>';
      leg += '<div class="li dl"><span class="dsk">'+imgs+'</span><span>'+it.text+'</span></div>';
    } else {
      leg += '<div class="li"><img src="'+RING(it.node)+'"/><img class="g" src="'+ICON(it.node)+'"/><span>'+it.text+'</span></div>';
    }
  });
  leg += '</div>';
  document.getElementById("bg").src = O.bg;
  document.getElementById("ui").innerHTML =
    '<div class="m-title">'+O.title+'<small>'+O.sub+'</small></div>' +
    '<div class="m-banner">無名武士　Lv.<b>1</b>　HP <b>30/30</b>　金幣 <b>0</b>　骰×<b>3</b>　武器：赤手空拳</div>' +
    svg + diff + html + here + leg +
    '<div class="m-bottom"><div class="m-scroll"><div class="h">目前：出發・'+start.label+'</div><div class="d">'+O.hint+'</div></div></div>';
}
