
(() => {
"use strict";
const WORLD = 2600, VIEW_W = 1280, VIEW_H = 720;
const PAD = 420;   // terrain image is padded with extra sea so the camera never shows the edge of the image
const Q = new URLSearchParams(location.search);
const SEED = +(Q.get("seed") || 20261224);
const VISION_R = +(Q.get("vision") || 340);
const BOSS_TURN = +(Q.get("bossturn") || 8);
const DEBUG = Q.get("debug") === "1";
const STATE = Q.get("state");
const START_Q = Q.get("start");
const OVERVIEW = Q.get("overview") === "1";   // zoomed-out whole-island view (debug/screenshot aid)
const ZOOM = OVERVIEW ? +(Q.get("ovzoom") || 0.36) : +(Q.get("zoom") || 1);
const CAM_DY = 44;   // centre the player in the area between the top and bottom bars so nodes are not hidden under the top bar

function mulberry32(a){ return function(){ a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }

function connected(N, edges){
  const adj = Array.from({length:N}, () => []);
  edges.forEach(([a, b]) => { adj[a].push(b); adj[b].push(a); });
  const seen = new Set([0]); const st = [0];
  while (st.length) { const u = st.pop(); for (const v of adj[u]) if (!seen.has(v)) { seen.add(v); st.push(v); } }
  return seen.size === N;
}

function buildGraph(seed){
  const rnd = mulberry32(seed);
  const C = WORLD / 2;
  const nodes = [{id:0, x:C, y:C, ring:0, type:"start", label:"營地"}];
  const edges = [];
  const rings = [ {r:185, n:6}, {r:360, n:9}, {r:545, n:12}, {r:735, n:14}, {r:920, n:12} ];
  const ringIds = [[0]];
  const MIN_D = 128;
  rings.forEach((R, ri) => {
    const ids = [];
    const off = rnd() * Math.PI * 2;
    for (let k = 0; k < R.n; k++) {
      let best = null;
      for (let tries = 0; tries < 40; tries++) {
        const a = off + (k + (rnd() - 0.5) * 0.55) * Math.PI * 2 / R.n;
        const r = R.r + (rnd() - 0.5) * 70;
        const x = C + Math.cos(a) * r, y = C + Math.sin(a) * r;
        let md = 1e9;
        for (const n of nodes) md = Math.min(md, Math.hypot(n.x - x, n.y - y));
        if (!best || md > best.md) best = {x, y, md};
        if (md >= MIN_D) break;
      }
      const id = nodes.length;
      nodes.push({id, x: best.x, y: best.y, ring: ri + 1});
      ids.push(id);
    }
    ringIds.push(ids);
  });
  const has = (a, b) => edges.some(e => (e[0] === a && e[1] === b) || (e[0] === b && e[1] === a));
  const add = (a, b) => { if (a !== b && !has(a, b)) edges.push([a, b]); };
  for (let ri = 1; ri < ringIds.length; ri++) {
    const inner = ringIds[ri - 1];
    for (const id of ringIds[ri]) {
      const n = nodes[id];
      const sorted = inner.map(j => [Math.hypot(nodes[j].x - n.x, nodes[j].y - n.y), j]).sort((a, b) => a[0] - b[0]);
      add(sorted[0][1], id);
      if (rnd() < 0.35 && sorted[1] && sorted[1][0] < 330) add(sorted[1][1], id);
    }
    for (const j of inner) {
      const linked = edges.some(e => (e[0] === j || e[1] === j) && (ringIds[ri].includes(e[0]) || ringIds[ri].includes(e[1])));
      if (!linked) {
        const nj = nodes[j];
        const best = ringIds[ri].map(id => [Math.hypot(nodes[id].x - nj.x, nodes[id].y - nj.y), id]).sort((a, b) => a[0] - b[0])[0][1];
        add(j, best);
      }
    }
    const ids = ringIds[ri];
    for (const id of ids) {
      const n = nodes[id];
      const near = ids.filter(j => j !== id).map(j => [Math.hypot(nodes[j].x - n.x, nodes[j].y - n.y), j]).sort((a, b) => a[0] - b[0]);
      const deg = ids.filter(j => has(id, j)).length;
      if (near[0][0] < 300 && rnd() < 0.55 && deg < 2) add(id, near[0][1]);
    }
  }
  const cross = (p1, p2, p3, p4) => {
    const d = (a, b, c) => (b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x);
    const d1 = d(p3, p4, p1), d2 = d(p3, p4, p2), d3 = d(p1, p2, p3), d4 = d(p1, p2, p4);
    return ((d1 > 0) !== (d2 > 0)) && ((d3 > 0) !== (d4 > 0));
  };
  for (let i = edges.length - 1; i >= 0; i--) {
    if (i >= edges.length) continue;
    const [a, b] = edges[i];
    if (nodes[a].ring === 0 || nodes[b].ring === 0) continue;
    for (let j = 0; j < edges.length; j++) {
      if (i === j) continue;
      const [c, d] = edges[j];
      if (a === c || a === d || b === c || b === d) continue;
      if (cross(nodes[a], nodes[b], nodes[c], nodes[d])) {
        const li = Math.hypot(nodes[a].x - nodes[b].x, nodes[a].y - nodes[b].y);
        const lj = Math.hypot(nodes[c].x - nodes[d].x, nodes[c].y - nodes[d].y);
        const drop = li >= lj ? i : j;
        const saved = edges.splice(drop, 1)[0];
        if (!connected(nodes.length, edges)) edges.splice(drop, 0, saved);
        else if (drop < i) i--;
        if (drop === i || !edges.includes(saved) && drop === i) break;
      }
    }
  }
  // extra cross-links on the outer rings so the rim is not a row of dead ends
  {
    const deg = id => edges.filter(e => e[0] === id || e[1] === id).length;
    const segsCross = (a, b) => edges.some(([c, d]) => a !== c && a !== d && b !== c && b !== d && cross(nodes[a], nodes[b], nodes[c], nodes[d]));
    const outer = nodes.filter(n => n.ring >= 3).map(n => n.id);
    const pairs = [];
    for (let i = 0; i < outer.length; i++) for (let j = i + 1; j < outer.length; j++) {
      const a = outer[i], b = outer[j];
      const d = Math.hypot(nodes[a].x - nodes[b].x, nodes[a].y - nodes[b].y);
      if (d < 430 && !has(a, b)) pairs.push([d, a, b]);
    }
    pairs.sort((p, q) => p[0] - q[0] || p[1] - q[1] || p[2] - q[2]);
    for (const [d, a, b] of pairs) {
      if (deg(a) >= 4 || deg(b) >= 4) continue;
      if (deg(a) >= 3 && deg(b) >= 3) continue;
      if (segsCross(a, b)) continue;
      add(a, b);
    }
  }
  const pool = ["battle","battle","battle","battle","event","event","elite","elite","chest","rest","shop"];
  const labels = {battle:"野盜營地", elite:"鐵面侍", chest:"殘跡寶箱", shop:"流浪商人", rest:"篝火", event:"迷霧之地", start:"營地"};
  for (const n of nodes) {
    if (n.id === 0) { n.baseType = pool[Math.floor(rnd() * pool.length)]; continue; }
    n.type = pool[Math.floor(rnd() * pool.length)];
    if (n.ring === 1 && n.type === "elite" && rnd() < 0.6) n.type = "battle";
    n.label = labels[n.type];
  }
  return {nodes, edges};
}
function adjacency(N, edges){
  const adj = Array.from({length:N}, () => []);
  edges.forEach(([a, b]) => { adj[a].push(b); adj[b].push(a); });
  adj.forEach(l => l.sort((x, y) => x - y));
  return adj;
}
function bfs(adj, src){
  const dist = new Array(adj.length).fill(Infinity), prev = new Array(adj.length).fill(-1);
  dist[src] = 0; const q = [src];
  for (let h = 0; h < q.length; h++) { const u = q[h]; for (const v of adj[u]) if (dist[v] === Infinity) { dist[v] = dist[u] + 1; prev[v] = u; q.push(v); } }
  return {dist, prev};
}

// the island terrain is fixed art, so the node layout stays on the default seed; ?seed= only changes the random start
const LAYOUT_SEED = 20261224;
const G = buildGraph(LAYOUT_SEED);
// nodes that landed in the river or the sea on the island art are nudged onto the nearest dry land
const LAND_SNAP = {2:[1403,1418], 9:[1366,933], 13:[1366,1677], 33:[1535,2048], 34:[1329,2087], 41:[1426,609], 42:[769,543], 53:[550,775]};
for (const [id, xy] of Object.entries(LAND_SNAP)) { G.nodes[+id].x = xy[0]; G.nodes[+id].y = xy[1]; }
const N = G.nodes.length;
const ADJ = adjacency(N, G.edges);
const distPx = (a, b) => Math.hypot(G.nodes[a].x - G.nodes[b].x, G.nodes[a].y - G.nodes[b].y);

// ---- random start: one seeded pick among the land nodes (all nodes are on the island), beaches included ----
const COAST = [867,897,858,730,727,722,860,510,594,677,737,743,764,634,581,574,522,558,571,567,487,502,389,455,425,380,427,561,395,387,373,369,367,243,231,247,208,164,139,314,366,341,277,136,226,204,133,298,67,153,150,51,103,35]; // px from each node to the open sea // px from each node to the sea
const BEACH_D = 200;
const degree = id => ADJ[id].length;
function withinHops(src, h){ const {dist} = bfs(ADJ, src); return dist.filter(d => d <= h).length; }
function pickStart(){
  if (START_Q !== null && START_Q !== "" && G.nodes[+START_Q]) return +START_Q;
  // playable starts: at least 2 exits and a decent neighbourhood within 3 steps
  const cands = G.nodes.filter(n => degree(n.id) >= 2 && withinHops(n.id, 3) >= 10).map(n => n.id);
  const r = mulberry32(SEED ^ 0x5bd1e995);
  return cands[Math.floor(r() * cands.length)];
}
const START = pickStart();
for (const n of G.nodes) {
  if (n.id === START) { n.type = "start"; n.label = "營地"; }
  else if (n.id === 0) { n.type = n.baseType; n.label = {battle:"野盜營地", elite:"鐵面侍", chest:"殘跡寶箱", shop:"流浪商人", rest:"篝火", event:"迷霧之地"}[n.type]; }
}

const S = {turn:0, pos:START, path:[START], visited:new Set([START]), revealed:new Set(),
  boss:{spawned:false, node:-1, spawnNode:-1, spotted:false, everSpotted:false, trail:[]}};

function revealAround(p){ for (const n of G.nodes) if (distPx(n.id, p) <= VISION_R) S.revealed.add(n.id); }
function bossVisible(){ return S.boss.spawned && distPx(S.boss.node, S.pos) <= VISION_R; }
function spawnBoss(){
  const {dist} = bfs(ADJ, S.pos);
  let cands = G.nodes.filter(n => distPx(n.id, S.pos) > VISION_R + 140 && dist[n.id] >= 5 && dist[n.id] <= 7);
  if (!cands.length) cands = G.nodes.filter(n => distPx(n.id, S.pos) > VISION_R + 60);
  if (!cands.length) cands = G.nodes.filter(n => n.id !== S.pos);
  cands.sort((a, b) => Math.abs(dist[a.id] - 6) - Math.abs(dist[b.id] - 6) || distPx(b.id, S.pos) - distPx(a.id, S.pos) || a.id - b.id);
  const pick = cands[0];
  S.boss.spawned = true; S.boss.node = pick.id; S.boss.spawnNode = pick.id; S.boss.trail = [pick.id];
}
function bossStep(){
  if (!S.boss.spawned || S.boss.node === S.pos) return;
  // one step along the shortest path: the neighbour of the Boss closest (in hops) to the player
  const {dist} = bfs(ADJ, S.pos);
  let best = -1;
  for (const v of ADJ[S.boss.node]) if (best < 0 || dist[v] < dist[best] || (dist[v] === dist[best] && v < best)) best = v;
  if (best >= 0 && dist[best] < dist[S.boss.node]) { S.boss.node = best; S.boss.trail.push(best); }
}
function checkBoss(){
  if (S.turn >= BOSS_TURN && !S.boss.spawned) spawnBoss();
  S.boss.spotted = bossVisible();
  if (S.boss.spotted) S.boss.everSpotted = true;
}
function moveTo(id, animate = true){
  if (!ADJ[S.pos].includes(id)) return false;
  S.pos = id; S.turn++; S.path.push(id); S.visited.add(id);
  if (S.boss.spawned && S.turn > BOSS_TURN) bossStep();
  revealAround(S.pos);
  checkBoss();
  render(animate);
  return true;
}
function reset(){
  S.turn = 0; S.pos = START; S.path = [START]; S.visited = new Set([START]); S.revealed = new Set();
  S.boss = {spawned:false, node:-1, spawnNode:-1, spotted:false, everSpotted:false, trail:[]};
  revealAround(START); checkBoss();
}
// scripted routes for the deterministic ?state= screenshots (node ids, one per turn)
const SCRIPTED_CENTRE = [6, 9, 16, 28, 29, 17, 11, 18, 19, 31, 47];
function nextOutward(){
  // deterministic step that heads away from the start, preferring unvisited nodes and avoiding the Boss
  let opts = ADJ[S.pos].filter(v => !(S.boss.spawned && v === S.boss.node));
  if (!opts.length) opts = ADJ[S.pos].slice();
  const fresh = opts.filter(v => !S.visited.has(v));
  if (fresh.length) opts = fresh;
  return opts.slice().sort((a, b) => distPx(b, START) - distPx(a, START) || a - b)[0];
}
// fixed screenshot route for the default random start (node 39): hidden Boss at turn 8, Boss enters vision at turn 11
const SCRIPTED_DEFAULT = [53, 52, 38, 25, 24, 37, 36, 23, 22, 14, 4];
function playScript(n){
  const fixed = START === 0 ? SCRIPTED_CENTRE : START === 39 ? SCRIPTED_DEFAULT : null;
  for (let i = 0; i < n; i++) moveTo(fixed ? fixed[i] : nextOutward(), false);
}

const world = document.getElementById("world");
const svg = document.getElementById("routes");
const nodesEl = document.getElementById("nodes");
const fog = document.getElementById("fog");
const fctx = fog.getContext("2d");
fog.width = WORLD + 2*PAD; fog.height = WORLD + 2*PAD;
// dense unexplored fog: near-black blue-grey with soft cloudy mottling (deterministic)
const fogTex = document.createElement("canvas");
fogTex.width = WORLD + 2*PAD; fogTex.height = WORLD + 2*PAD;
{
  const t = fogTex.getContext("2d");
  t.fillStyle = "rgb(11,15,21)"; t.fillRect(0, 0, WORLD + 2*PAD, WORLD + 2*PAD);
  const r = mulberry32(LAYOUT_SEED ^ 0x9e3779b9);
  for (let i = 0; i < 420; i++) {
    const x = r() * (WORLD + 2*PAD), y = r() * (WORLD + 2*PAD), rad = 90 + r() * 260;
    const g = t.createRadialGradient(x, y, 0, x, y, rad);
    const light = r() < 0.6;
    g.addColorStop(0, light ? "rgba(70,84,104,0.16)" : "rgba(0,0,0,0.22)");
    g.addColorStop(1, "rgba(0,0,0,0)");
    t.fillStyle = g; t.beginPath(); t.arc(x, y, rad, 0, Math.PI * 2); t.fill();
  }
}
const ICON = t => "icons_emblem/badge_" + t + ".png";   // white flat emblems inside the charcoal shield badge with white border
const UNKNOWN_ICON = "icons_emblem/badge_unknown.png";
// Boss emblem (ref_helmet_icons bottom-right two icons): ?boss=dragon (default, dragon/demon helmet) | ?boss=point (variant A: pointed hood with star) | ?boss=skull (variant B) | ?boss=current (old horned skull, file badge_boss.png unchanged)
// _close: Boss emblems redrawn to closely follow ref_helmet_icons bottom row 3rd (pointed hood) and bottom-right (skull). Previous variants kept at badge_boss_{point,skull}.png
// dragon: Boss emblem drawn to closely follow ref_row2_last (second row, far right: dragon/demon helmet with tall spikes), original SVG drawing, not cut or traced from the stock sheet
const BOSS_VARIANTS = {dragon: "icons_emblem/badge_boss_dragon_close.png", point: "icons_emblem/badge_boss_point_close.png", skull: "icons_emblem/badge_boss_skull_close.png", current: "icons_emblem/badge_boss.png"};
const BOSS_Q = (Q.get("boss") || "dragon").toLowerCase();
const BOSS_VARIANT = BOSS_VARIANTS[BOSS_Q] ? BOSS_Q : "dragon";
const BOSS_ICON = BOSS_VARIANTS[BOSS_VARIANT];   // white ? inside the dashed charcoal shield
// player marker: flat solid-colour side-profile helmet (純色側面騎士頭盔), one variant per character (個icon取決於玩家用咩角色).
// ?char=samurai (default, the HUD character 無名武士 / 無銘武士), ?char=knight, ?char=general. Flat yellow king kept at icons_emblem/player_king_yellow.png
// front-facing solid helmet icons like ref_helmet_icons: flat yellow silhouette, details cut out as negative space. Side-profile helmets kept at icons_emblem/player_helmet_{samurai,knight,general}.png
// _close: redrawn to closely follow the reference icons' shapes/proportions (original SVG drawings, not traced or cut from the sheet). Previous front helmets kept at icons_emblem/player_helmet_front_{samurai,knight,general}.png
const CHARACTERS = {samurai: "icons_emblem/player_helmet_front_samurai_close.png", knight: "icons_emblem/player_helmet_front_knight_close.png", general: "icons_emblem/player_helmet_front_general_close.png"};
const CHAR_Q = (Q.get("char") || "samurai").toLowerCase();
const CHARACTER = CHARACTERS[CHAR_Q] ? CHAR_Q : "samurai";
// player icon redesign (用戶：「個玩家個icon同我重新設計」/「幫改」): original flat yellow #ffd21f designs, not copied from the stock sheet.
// ?player=1 simple clean helmet per character | ?player=2 front-facing armoured bust per character | ?player=3 map pin with a diamond crest (character-neutral) | ?player=4 swallow-tail pennant on a pole (character-neutral) | ?player=current (default, or no param) = the _close helmet per character, unchanged
const PLAYER_DESIGNS = {
  "1": {samurai: "icons_emblem/player_d1_helmet_samurai.png", knight: "icons_emblem/player_d1_helmet_knight.png", general: "icons_emblem/player_d1_helmet_general.png"},
  "2": {samurai: "icons_emblem/player_d2_bust_samurai.png", knight: "icons_emblem/player_d2_bust_knight.png", general: "icons_emblem/player_d2_bust_general.png"},
  "3": {samurai: "icons_emblem/player_d3_pin.png", knight: "icons_emblem/player_d3_pin.png", general: "icons_emblem/player_d3_pin.png"},
  "4": {samurai: "icons_emblem/player_d4_pennant.png", knight: "icons_emblem/player_d4_pennant.png", general: "icons_emblem/player_d4_pennant.png"},
  current: CHARACTERS,
  // white pennant (用戶：「要第4個純白，中間有角色圖標」): design 4 swallow-tail pennant recoloured flat pure white #ffffff with a very thin charcoal #1d2128 edge for separation,
  // the diamond replaced by that character's _close helmet recoloured charcoal #1d2128. Default player marker.
  white: {samurai: "icons_emblem/player_pennant_white_samurai.png", knight: "icons_emblem/player_pennant_white_knight.png", general: "icons_emblem/player_pennant_white_general.png"}};
const PLAYER_Q = (Q.get("player") || "white").toLowerCase();
const PLAYER_DESIGN = PLAYER_DESIGNS[PLAYER_Q] ? PLAYER_Q : "white";
const PLAYER_ICON = PLAYER_DESIGNS[PLAYER_DESIGN][CHARACTER];   // earlier: flat solid-colour yellow king kept at icons_emblem/player_king_yellow.png (純黃色); charcoal + white king kept at icons_emblem/player_king_flat.png; earlier still (純黃色); charcoal + white king kept at icons_emblem/player_king_flat.png; earlier: flat solid-colour charcoal + white king with cross, sword and crown shield (棋子, ref_king_pawn); flat pawn kept at icons_emblem/player_pawn_flat.png; shaded theme pawn kept at icons_emblem/player_pawn_theme.png, blue-and-gold pawn at icons_emblem/player_pawn.png, banner at icons_emblem/player_banner.png, flag at icons_emblem/player_flag.png
const nodeEls = [];
let pflag = null;

function buildDom(){
  svg.setAttribute("viewBox", "0 0 " + WORLD + " " + WORLD);
  svg.setAttribute("width", WORLD); svg.setAttribute("height", WORLD);
  let p = "";
  G.edges.forEach(([a, b]) => {
    const A = G.nodes[a], B = G.nodes[b];
    p += '<path class="route" data-a="' + a + '" data-b="' + b + '" d="M' + A.x.toFixed(1) + ',' + A.y.toFixed(1) + ' L' + B.x.toFixed(1) + ',' + B.y.toFixed(1) + '"/>';
  });
  svg.innerHTML = p;
  G.nodes.forEach(n => {
    const el = document.createElement("div");
    el.className = "onode " + n.type;
    el.style.left = n.x + "px"; el.style.top = n.y + "px";
    el.dataset.id = n.id;
    el.innerHTML = '<div class="ring"></div><img class="badge" src="' + ICON(n.type) + '" alt=""><div class="iglow"></div><div class="lbl">' + n.label + '</div>';
    el.addEventListener("click", () => { if (el.classList.contains("reach")) moveTo(n.id, true); });
    nodesEl.appendChild(el); nodeEls.push(el);
  });
  const boss = document.createElement("div");
  boss.className = "onode bossmark hidden"; boss.id = "bossmark";
  boss.innerHTML = '<div class="omen"></div><img class="badge" src="' + BOSS_ICON + '" alt=""><div class="iglow" style="-webkit-mask-image:url(&quot;' + BOSS_ICON + '&quot;);mask-image:url(&quot;' + BOSS_ICON + '&quot;)"></div><div class="lbl">BOSS</div>';
  nodesEl.appendChild(boss);
  // player marker: flat solid gold flag (no shield), layered outside/above the current node's own badge
  pflag = document.createElement("img");
  pflag.className = "pflag helmet"; pflag.src = PLAYER_ICON; pflag.dataset.character = CHARACTER; pflag.dataset.design = PLAYER_DESIGN; pflag.classList.toggle("flow", PLAYER_DESIGN === "white"); pflag.alt = "";
  const legend = document.getElementById("legend");
  const items = [["start","起點・營地"],["battle","戰鬥"],["elite","精銳"],["chest","寶箱"],["shop","商店"],["rest","休息"],["event","事件"]];
  legend.innerHTML = items.map(([t, l]) => '<span class="lg"><img src="' + ICON(t) + '">' + l + '</span>').join("") +
    '<span class="lg"><img class="unk" src="' + UNKNOWN_ICON + '">未知</span>' +
    '<span class="lg boss"><img src="' + BOSS_ICON + '">BOSS</span>' +
    '<span class="lg"><i class="sw reach"></i>可前往</span><span class="lg"><i class="sw vis"></i>視野範圍</span>';
}

let cam = {x: WORLD/2, y: WORLD/2};
function render(animate){
  const P = G.nodes[S.pos];
  world.classList.toggle("animate", !!animate);
  cam = {x: P.x, y: P.y};
  if (OVERVIEW) {
    cam = {x: WORLD/2, y: WORLD/2};
    world.style.transform = "translate(" + (VIEW_W/2 - WORLD/2*ZOOM).toFixed(1) + "px, " + (VIEW_H/2 - WORLD/2*ZOOM).toFixed(1) + "px) scale(" + ZOOM + ")";
  } else {
    world.style.transform = "translate(" + (VIEW_W/2 - P.x).toFixed(1) + "px, " + (VIEW_H/2 + CAM_DY - P.y).toFixed(1) + "px)";
  }

  const reach = new Set(ADJ[S.pos]);
  const inVision = i => distPx(i, S.pos) <= VISION_R;
  nodeEls.forEach((el, i) => {
    const seen = DEBUG || OVERVIEW || S.revealed.has(i);
    // unseen nodes stay visible through the fog as neutral unknown "?" markers
    el.classList.remove("hidden");
    el.classList.toggle("unknown", !seen);
    el.classList.toggle("memory", seen && !DEBUG && !OVERVIEW && !inVision(i));
    el.classList.toggle("cur", i === S.pos);
    el.classList.toggle("reach", reach.has(i) && i !== S.pos);
    el.classList.toggle("visited", S.visited.has(i));
    const img = el.querySelector(".badge");
    // every node keeps showing its own badge (type icon, or "?" while unseen);
    // the player is marked by a separate gold flag planted on top of the current node's badge (see .pflag)
    const want = seen ? ICON(G.nodes[i].type) : UNKNOWN_ICON;
    if (img.getAttribute("src") !== want) img.setAttribute("src", want);
    // inner glow is clipped to this node's badge shape (mask = the badge image itself)
    const ig = el.querySelector(".iglow");
    if (ig.dataset.mask !== want) { ig.dataset.mask = want; ig.style.webkitMaskImage = ig.style.maskImage = 'url("' + want + '")'; }
    el.querySelector(".lbl").style.visibility = seen ? "" : "hidden";
    el.querySelector(".ring").className = "ring" + (i === S.pos ? " cur" : reach.has(i) ? " reach" : "");
    // move the player flag onto the node the player stands on; it leaves with the player
    if (i === S.pos && pflag.parentNode !== el) el.appendChild(pflag);
  });
  svg.querySelectorAll(".route").forEach(pth => {
    const a = +pth.dataset.a, b = +pth.dataset.b;
    const known = DEBUG || OVERVIEW || (S.revealed.has(a) && S.revealed.has(b));
    pth.classList.remove("hidden");
    // branches in the fog are drawn dimmed but readable
    pth.classList.toggle("fog", !known);
    pth.classList.toggle("memory", known && !DEBUG && !OVERVIEW && !(inVision(a) && inVision(b)));
    const walked = S.path.some((v, k) => k > 0 && ((S.path[k-1] === a && v === b) || (S.path[k-1] === b && v === a)));
    pth.classList.toggle("walked", walked);
    const avail = (a === S.pos && reach.has(b)) || (b === S.pos && reach.has(a));
    pth.classList.toggle("avail", avail);
  });
  const bm = document.getElementById("bossmark");
  const showBoss = S.boss.spawned && bossVisible();   // never shown outside the vision radius
  if (S.boss.spawned) { const B = G.nodes[S.boss.node]; bm.style.left = B.x + "px"; bm.style.top = B.y + "px"; }
  bm.classList.toggle("hidden", !showBoss);
  bm.classList.toggle("onplayer", S.boss.spawned && S.boss.node === S.pos);

  drawFog();
  updateHud();
}

function drawFog(){
  const ox = PAD, oy = PAD;
  fctx.setTransform(1, 0, 0, 1, 0, 0);
  fctx.globalCompositeOperation = "source-over";
  if (DEBUG || OVERVIEW) { fctx.clearRect(0, 0, WORLD + 2*PAD, WORLD + 2*PAD); return; }
  fctx.drawImage(fogTex, 0, 0);
  fctx.globalCompositeOperation = "destination-out";
  const stamp = (wx, wy, r, alpha, soft) => {
    const x = wx + ox, y = wy + oy;
    const g = fctx.createRadialGradient(x, y, r * soft, x, y, r);
    g.addColorStop(0, "rgba(0,0,0," + alpha + ")");
    g.addColorStop(0.75, "rgba(0,0,0," + (alpha * 0.92) + ")");
    g.addColorStop(1, "rgba(0,0,0,0)");
    fctx.fillStyle = g;
    fctx.beginPath(); fctx.arc(x, y, r, 0, Math.PI * 2); fctx.fill();
  };
  for (const id of S.path) { const n = G.nodes[id]; stamp(n.x, n.y, VISION_R * 1.02, 0.74, 0.62); }
  const P = G.nodes[S.pos];
  stamp(P.x, P.y, VISION_R, 1.0, 0.80);
  fctx.globalCompositeOperation = "source-over";
  const px = P.x + ox, py = P.y + oy;
  const v = fctx.createRadialGradient(px, py, VISION_R * 0.72, px, py, VISION_R * 1.04);
  v.addColorStop(0, "rgba(6,9,14,0)");
  v.addColorStop(1, "rgba(6,9,14,0.22)");
  fctx.fillStyle = v; fctx.beginPath(); fctx.arc(px, py, VISION_R * 1.04, 0, Math.PI * 2); fctx.fill();
  fctx.strokeStyle = "rgba(200,225,255,0.16)"; fctx.lineWidth = 1.5;
  fctx.beginPath(); fctx.arc(px, py, VISION_R, 0, Math.PI * 2); fctx.stroke();
}

function updateHud(){
  document.getElementById("turn").textContent = "第 " + S.turn + " 回合";
  const bs = document.getElementById("bossStatus");
  if (!S.boss.spawned) { bs.textContent = "BOSS 出沒倒數：" + (BOSS_TURN - S.turn) + " 回合"; bs.className = "boss-status calm"; }
  else if (bossVisible()) { bs.textContent = "⚠ BOSS 進入視野！"; bs.className = "boss-status spotted"; }
  else { bs.textContent = "⚠ BOSS 已出沒（位置不明）"; bs.className = "boss-status hidden-boss"; }
  const hint = document.getElementById("hint");
  if (S.boss.spawned && S.boss.node === S.pos) hint.textContent = "BOSS 追上了你！";
  else if (!S.boss.spawned) hint.textContent = "點擊發光的相鄰節點移動 ・ 每走一步為 1 回合 ・ 自由探索四方";
  else if (bossVisible()) hint.textContent = "BOSS 已進入你的視野，牠正逐步逼近";
  else hint.textContent = "BOSS 已在視野外某處出沒，每回合向你靠近一步";
}

buildDom();
reset();
if (STATE === "explore") playScript(4);
else if (STATE === "boss_hidden") playScript(8);
else if (STATE === "boss_spotted") playScript(11);
render(false);
document.body.dataset.ready = "1";

window.OPENMAP = {S, G, ADJ, moveTo, VISION_R, BOSS_TURN, bossVisible, START, SEED,
  info(){ return {turn:S.turn, pos:S.pos, path:S.path.slice(), nodes:N, edges:G.edges.length,
    boss:{...S.boss, visible:bossVisible(), distPx:S.boss.spawned ? Math.round(distPx(S.boss.node, S.pos)) : null,
      hops:S.boss.spawned ? bfs(ADJ, S.pos).dist[S.boss.node] : null},
    start:START, startCoastPx:COAST[START], startOnBeach:COAST[START] <= BEACH_D, startDegree:degree(START),
    playerFromCentre: Math.round(Math.hypot(G.nodes[S.pos].x - WORLD/2, G.nodes[S.pos].y - WORLD/2))}; }};
})();

