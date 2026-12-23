#!/usr/bin/env python3
# -*- coding: utf-8 -*-
from pathlib import Path

# Build HTML without using dollar-brace in this source beyond Python
parts = []
parts.append("""<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>無銘之途 — 網頁預覽</title>
<style>
  :root { --ink:#f2ecdf; --muted:#b8b0a0; --panel:rgba(18,16,28,.82); --accent:#c45c4a; --gold:#d4b56a; }
  * { box-sizing:border-box; }
  body { margin:0; background:#0c0d12; color:var(--ink); font-family:"Noto Sans CJK TC","Noto Serif CJK TC",sans-serif; }
  #wrap { max-width:1100px; margin:0 auto; padding:12px; }
  h1 { margin:8px 0 4px; font-size:28px; letter-spacing:.12em; }
  .sub { color:var(--muted); margin-bottom:12px; font-size:14px; }
  #stage { position:relative; width:100%; height:640px; border:1px solid #3a3428; border-radius:12px; overflow:hidden; background:#151822; }
  #bg { position:absolute; inset:0; width:100%; height:100%; object-fit:cover; opacity:.85; }
  #ui { position:absolute; inset:0; display:flex; flex-direction:column; padding:14px; }
  .top { display:flex; justify-content:space-between; gap:12px; }
  .panel { background:var(--panel); border:1px solid #6a5a3a; border-radius:10px; padding:10px 12px; backdrop-filter:blur(4px); }
  .status { font-size:14px; line-height:1.5; }
  .title { font-size:22px; font-weight:700; text-shadow:0 2px 8px #000; }
  .mid { flex:1; position:relative; }
  .lane { position:absolute; left:8%; right:8%; bottom:120px; height:8px; display:flex; gap:8px; }
  .slot { flex:1; background:rgba(255,255,255,.12); border-radius:4px; }
  .fighter { position:absolute; bottom:130px; width:140px; height:180px; transition:left .25s ease; transform-origin:center bottom; }
  .fighter img { width:100%; height:100%; object-fit:contain; filter:drop-shadow(0 8px 12px rgba(0,0,0,.55)); }
  .fighter .hp { text-align:center; font-size:13px; margin-top:-8px; text-shadow:0 1px 3px #000; }
  .mapgrid { display:flex; gap:18px; justify-content:center; align-items:center; height:100%; padding-bottom:40px; }
  .col { display:flex; flex-direction:column; gap:14px; }
  .node { width:72px; height:48px; border-radius:10px; border:2px solid #d4b56a; color:#fff; font-weight:700; cursor:pointer; }
  .node:disabled { opacity:.35; cursor:default; border-color:#444; }
  .bottom { display:flex; flex-direction:column; gap:8px; }
  .log { min-height:72px; max-height:110px; overflow:auto; font-size:13px; white-space:pre-wrap; color:#e8e0d0; }
  .row { display:flex; flex-wrap:wrap; gap:8px; align-items:center; }
  button.act { background:#7a3030; color:#fff; border:1px solid var(--gold); border-radius:8px; padding:10px 14px; font-size:15px; cursor:pointer; }
  button.act:hover { filter:brightness(1.1); }
  button.die { min-width:84px; background:#2a2835; border:2px solid #888; border-radius:10px; color:#fff; padding:10px 8px; font-size:14px; }
  .die.attack{border-color:#c83c3c} .die.defense{border-color:#3c78c8} .die.heal{border-color:#3cb46e}
  .die.move{border-color:#c8aa3c} .die.turn{border-color:#a050c8} .die.blank{border-color:#666} .die.heavy{border-color:#ff3030}
  .hint { color:var(--gold); font-size:14px; }
  .note { margin-top:10px; color:var(--muted); font-size:12px; }
</style>
</head>
<body>
<div id="wrap">
  <h1>無銘之途 <span style="font-size:14px;color:var(--muted)">網頁預覽 v0.1（唔取代 Unity 專案）</span></h1>
  <div class="sub">橫向回合制・行動骰・分支地圖・野外探索。面向決定傷害：正擊 / 側擊 / 背擊。</div>
  <div id="stage">
    <img id="bg" alt=""/>
    <div id="ui"></div>
  </div>
  <div class="note">完整交付喺 Unity 專案資料夾 mumei-prototype。呢頁只係方便即時試玩同截圖。</div>
</div>
<script>
""")

# JS with string concat only — no template literals
parts.append(r"""
const FACES = ["attack","defense","heal","move","turn","blank"];
const FACE_ZH = {attack:"攻擊",defense:"防禦",heal:"回復",move:"移動",turn:"轉身",blank:"空白",heavy:"重擊"};
const NODE_ZH = {battle:"戰",elite:"精",chest:"箱",shop:"店",rest:"息",event:"探",boss:"王"};
const NODE_COLOR = {battle:"#a33",elite:"#73a",chest:"#a83",shop:"#368",rest:"#385",event:"#a53",boss:"#c22"};
let progress, map, phase, currentId, combat, eventDef, eventDone;

function resetProgress(){
  progress = {name:"無銘武士", maxHp:30, hp:30, level:1, xp:0, gold:0, dice:3,
    weapon:{id:"fist",name:"赤手空拳",bonus:0,upgrade:null,upN:0}, shield:null};
}
function dieFaces(){
  let f = FACES.slice();
  function apply(eq){
    if(!eq || !eq.upgrade || !eq.upN) return;
    let n = eq.upN;
    for(let i=0;i<f.length && n>0;i++) if(f[i]==="blank"){ f[i]=eq.upgrade; n--; }
  }
  apply(progress.weapon); apply(progress.shield); return f;
}
function rand(a,b){ return a + Math.floor(Math.random()*(b-a)); }
function pick(arr){ return arr[rand(0,arr.length)]; }
function statusLine(){
  return progress.name + "  Lv." + progress.level + "  HP " + progress.hp + "/" + progress.maxHp +
    "  金幣 " + progress.gold + "  骰×" + progress.dice + "  武器：" + progress.weapon.name;
}
function genMap(){
  const nodes=[]; let id=0;
  nodes.push({id:id++,col:0,row:0,type:"battle",title:"出發・林緣",cleared:false,next:[]});
  let prev=[nodes[0]];
  for(let c=1;c<=5;c++){
    const rows = c===5 ? 1 : rand(2,4);
    const col=[];
    for(let r=0;r<rows;r++){
      let type = c===5 ? "boss" : pick(["battle","battle","event","elite","chest","rest","shop","battle"]);
      const n={id:id++,col:c,row:r,type:type,title:titleOf(type),cleared:false,next:[]};
      nodes.push(n); col.push(n);
    }
    prev.forEach(function(p){
      const links = rand(1, Math.min(3,col.length)+1);
      const sh = col.slice().sort(function(){ return Math.random()-0.5; });
      for(let i=0;i<links;i++) if(p.next.indexOf(sh[i].id)<0) p.next.push(sh[i].id);
    });
    col.forEach(function(n){
      if(!prev.some(function(p){ return p.next.indexOf(n.id)>=0; }))
        prev[rand(0,prev.length)].next.push(n.id);
    });
    prev=col;
  }
  return nodes;
}
function titleOf(t){
  return ({battle:"遭遇・野盜",elite:"精銳・鐵面侍",chest:"寶箱・殘跡",shop:"流浪商人",rest:"篝火休憩",event:"野外探索",boss:"區域頭目・吞兵餘影"})[t];
}
function node(id){ for(let i=0;i<map.length;i++) if(map[i].id===id) return map[i]; return null; }
function setBg(name){ document.getElementById("bg").src = "assets/" + name + ".jpg"; }

function render(){
  const ui = document.getElementById("ui");
  const st = statusLine();
  if(phase==="title"){
    setBg("bg_map");
    ui.innerHTML = '<div class="top"><div class="title">無銘之途</div><div class="panel status">' + st + '</div></div>' +
      '<div class="mid" style="display:flex;align-items:center;justify-content:center;flex-direction:column;gap:12px">' +
      '<div class="panel hint">吞兵王吞盡天下銘兵。赤手空拳，踏入野外。</div>' +
      '<button class="act" id="start">開始旅途</button><button class="act" id="help">說明</button></div>' +
      '<div class="bottom"><div class="panel log" id="log">原型預覽 — 地圖／行動骰／面向／探索／裝備</div></div>';
    document.getElementById("start").onclick = function(){ resetProgress(); map=genMap(); currentId=0; phase="map"; render(); };
    document.getElementById("help").onclick = function(){
      document.getElementById("log").textContent = "戰鬥：每回合擲行動骰，可重擲一次。正擊×1、側擊×1.35、背擊×1.75。\n探索：事件要求特定行動面。裝備會改骰面。";
    };
  } else if(phase==="map"){
    setBg("bg_map");
    const cur = node(currentId);
    const avail = {};
    if(!cur.cleared) avail[currentId]=true;
    else cur.next.forEach(function(i){ avail[i]=true; });
    const byCol = {};
    map.forEach(function(n){ (byCol[n.col]=byCol[n.col]||[]).push(n); });
    let cols = "";
    Object.keys(byCol).sort(function(a,b){ return a-b; }).forEach(function(c){
      cols += '<div class="col">';
      byCol[c].forEach(function(n){
        const dis = !avail[n.id];
        cols += '<button class="node" style="background:' + NODE_COLOR[n.type] + '" ' + (dis?"disabled":"") +
          ' data-id="' + n.id + '">' + NODE_ZH[n.type] + '</button>';
      });
      cols += '</div>';
    });
    ui.innerHTML = '<div class="top"><div class="title">野外路線</div><div class="panel status">' + st + '</div></div>' +
      '<div class="mid"><div class="mapgrid">' + cols + '</div></div>' +
      '<div class="bottom"><div class="hint">選擇下一站。目前：' + cur.title + '</div>' +
      '<div class="panel log">' + cur.title + ' — 撳節點進入。</div></div>';
    ui.querySelectorAll(".node").forEach(function(b){
      b.onclick = function(){ enter(parseInt(b.getAttribute("data-id"),10)); };
    });
  } else if(phase==="combat"){
    setBg(combat.bg);
    const p = combat.player, e = combat.enemy;
    const px = (8 + p.pos*17) + "%";
    const ex = (8 + e.pos*17) + "%";
    let diceRow = "";
    if(combat.phase==="assign"){
      combat.roll.forEach(function(f){ diceRow += '<button class="die ' + f + '">' + FACE_ZH[f] + '</button>'; });
    }
    let acts = "";
    if(combat.phase==="assign" && !combat.rerolled) acts += '<button class="act" id="reroll">重擲一次</button>';
    if(combat.phase==="assign") acts += '<button class="act" id="resolve">執行全部行動</button>';
    ui.innerHTML = '<div class="top"><div class="title">' + (combat.boss?"頭目戰":combat.elite?"精銳戰":"戰鬥") +
      '</div><div class="panel status">' + st + '</div></div>' +
      '<div class="mid"><div class="lane"><div class="slot"></div><div class="slot"></div><div class="slot"></div><div class="slot"></div><div class="slot"></div></div>' +
      '<div class="fighter" style="left:' + px + '; transform:scaleX(' + p.facing + ')"><img src="assets/' + p.img + '"/>' +
      '<div class="hp">' + p.name + ' HP ' + p.hp + '/' + p.maxHp + ' 擋' + p.block + ' ' + (p.facing>0?"→":"←") + '</div></div>' +
      '<div class="fighter" style="left:' + ex + '; transform:scaleX(' + e.facing + ')"><img src="assets/' + e.img + '"/>' +
      '<div class="hp">' + e.name + ' HP ' + e.hp + '/' + e.maxHp + ' 擋' + e.block + ' ' + (e.facing>0?"→":"←") + '</div></div></div>' +
      '<div class="bottom"><div class="row">' + diceRow + acts + '</div><div class="panel log">' + combat.log + '</div></div>';
    const rr = document.getElementById("reroll");
    if(rr) rr.onclick = function(){
      combat.roll = rollDice(); combat.rerolled = true;
      combat.log = "重擲：" + combat.roll.map(function(f){ return FACE_ZH[f]; }).join("、") + "\n" + combat.log;
      render();
    };
    const rs = document.getElementById("resolve");
    if(rs) rs.onclick = resolvePlayer;
  } else if(phase==="event"){
    setBg("bg_forest");
    ui.innerHTML = '<div class="top"><div class="title">探索・' + eventDef.title + '</div><div class="panel status">' + st + '</div></div>' +
      '<div class="mid" style="display:flex;align-items:center;justify-content:center"><div class="panel" style="max-width:640px">' +
      eventDef.body + '<br/><br/>需要：<b>' + FACE_ZH[eventDef.need] + '</b></div></div>' +
      '<div class="bottom"><div class="row">' +
      (eventDone ? '<button class="act" id="cont">繼續</button>' : '<button class="act" id="eroll">擲行動骰</button>') +
      '</div><div class="panel log">' + (eventDef.log||"") + '</div></div>';
    const er = document.getElementById("eroll"); if(er) er.onclick = rollEvent;
    const ct = document.getElementById("cont"); if(ct) ct.onclick = function(){ completeNode(currentId); };
  } else if(phase==="gameover" || phase==="victory"){
    setBg("bg_map");
    ui.innerHTML = '<div class="top"><div class="title">' + (phase==="victory"?"區域勝利":"旅途中斷") +
      '</div><div class="panel status">' + st + '</div></div>' +
      '<div class="mid" style="display:flex;align-items:center;justify-content:center;flex-direction:column;gap:12px">' +
      '<div class="panel hint">' + (phase==="victory"?"你擊敗了吞兵餘影。原型到此為止。":"銘兵未歸……再試一次？") + '</div>' +
      '<button class="act" id="again">再走一趟</button><button class="act" id="home">回標題</button></div>' +
      '<div class="bottom"><div class="panel log"></div></div>';
    document.getElementById("again").onclick = function(){ resetProgress(); map=genMap(); currentId=0; phase="map"; render(); };
    document.getElementById("home").onclick = function(){ phase="title"; render(); };
  }
}

function enter(id){
  currentId = id; const n = node(id);
  if(n.type==="battle") startCombat(false,false,"bg_forest");
  else if(n.type==="elite") startCombat(true,false,"bg_ruins");
  else if(n.type==="boss") startCombat(false,true,"bg_mountain");
  else if(n.type==="chest"){ const loot=lootItem(); equip(loot); alert("寶箱："+loot.name); completeNode(id); }
  else if(n.type==="rest"){ const h=Math.max(8, Math.floor(progress.maxHp/3)); progress.hp=Math.min(progress.maxHp, progress.hp+h); alert("篝火回復 "+h); completeNode(id); }
  else if(n.type==="shop"){
    if(progress.gold>=8){ progress.gold-=8; equip({id:"wood",name:"木刀",bonus:1,upgrade:"attack",upN:1}); alert("買下木刀"); }
    else alert("金幣不足，商人揮手送你離開");
    completeNode(id);
  } else if(n.type==="event") startEvent();
}
function completeNode(id){
  const n = node(id); n.cleared = true;
  if(n.type==="boss"){ phase="victory"; render(); return; }
  phase="map"; render();
}
function lootItem(){
  return pick([
    {id:"wood",name:"木刀",bonus:1,upgrade:"attack",upN:1},
    {id:"long",name:"長刃",bonus:2,upgrade:"heavy",upN:1},
    {id:"shield",name:"圓盾",bonus:0,upgrade:"defense",upN:1,shield:true}
  ]);
}
function equip(item){ if(item.shield) progress.shield=item; else progress.weapon=item; }

function startCombat(elite,boss,bg){
  phase="combat";
  combat = {
    elite:elite, boss:boss, bg:bg,
    player:{name:progress.name,maxHp:progress.maxHp,hp:progress.hp,pos:1,facing:1,atk:4+progress.weapon.bonus,def:2+(progress.shield?1:0),block:0,img:"samurai_idle.png"},
    enemy:{name:boss?"吞兵餘影":elite?"鐵面侍":"野盜",maxHp:boss?40:elite?24:14,hp:boss?40:elite?24:14,pos:3,facing:-1,atk:boss?7:elite?5:3,def:(elite||boss)?3:1,block:0,img:(elite||boss)?"enemy_elite.png":"enemy_bandit.png"},
    phase:"assign", rerolled:false, roll:rollDice(), log:""
  };
  combat.log = "擲骰：" + combat.roll.map(function(f){ return FACE_ZH[f]; }).join("、") + "（可重擲一次）";
  render();
}
function rollDice(){ const faces=dieFaces(); const out=[]; for(let i=0;i<progress.dice;i++) out.push(pick(faces)); return out; }
function dirMult(a,d){
  const delta = d.pos - a.pos; if(delta===0) return 1;
  const fromRight = delta < 0; const defFacesRight = d.facing > 0;
  const fromBack = defFacesRight ? fromRight : !fromRight;
  if(fromBack) return 1.75; if(a.facing===d.facing) return 1.35; return 1;
}
function dirLabel(a,d){ const m=dirMult(a,d); return m>=1.7?"背擊":m>=1.3?"側擊":"正擊"; }
function resolveFace(self,other,face,isP){
  let line="";
  if(face==="attack" || face==="heavy"){
    if(Math.abs(self.pos-other.pos)>1) line = self.name + "攻擊打空（太遠）。";
    else {
      const base = self.atk + (face==="heavy"?4:0);
      const dmg = Math.max(1, Math.round(base * dirMult(self,other)));
      const abs = Math.min(other.block, dmg); other.block -= abs; const lost = dmg - abs; other.hp = Math.max(0, other.hp-lost);
      line = self.name + "發動" + (face==="heavy"?"重擊":"攻擊") + "（" + dirLabel(self,other) + "）造成 " + dmg + (abs?("（擋"+abs+"）"):"");
    }
  } else if(face==="defense"){ const b=self.def+2; self.block+=b; line=self.name+"防禦，格擋+"+b; }
  else if(face==="heal"){ const a=4; self.hp=Math.min(self.maxHp,self.hp+a); if(isP) progress.hp=self.hp; line=self.name+"回復 "+a; }
  else if(face==="move"){ const n=Math.max(0,Math.min(4,self.pos+self.facing)); if(n===self.pos) line=self.name+"無法移動"; else { self.pos=n; line=self.name+"移到位置 "+(n+1); } }
  else if(face==="turn"){ self.facing *= -1; line=self.name+"轉身"; }
  else line=self.name+"空白無效果";
  combat.log = line + "\n" + combat.log;
}
function resolvePlayer(){
  combat.player.block=0;
  combat.roll.forEach(function(f){ resolveFace(combat.player, combat.enemy, f, true); });
  progress.hp = combat.player.hp;
  if(combat.enemy.hp<=0){ winCombat(); return; }
  combat.enemy.block=0;
  const e=combat.enemy, p=combat.player;
  let face="attack";
  if(Math.abs(e.pos-p.pos)>1 && Math.random()<0.45) face="move";
  else if(dirMult(e,p)<1.3 && Math.random()<0.7) face="turn";
  else if(Math.random()<0.25) face="defense";
  resolveFace(e,p,face,false);
  progress.hp = p.hp;
  if(p.hp<=0){ phase="gameover"; render(); return; }
  combat.roll = rollDice(); combat.rerolled=false; combat.phase="assign";
  combat.log = "擲骰：" + combat.roll.map(function(f){ return FACE_ZH[f]; }).join("、") + "\n" + combat.log;
  render();
}
function winCombat(){
  progress.hp = combat.player.hp;
  progress.gold += combat.boss?25:combat.elite?12:5;
  progress.xp += combat.boss?20:combat.elite?12:6;
  while(progress.xp >= progress.level*10){
    progress.xp -= progress.level*10; progress.level++; progress.maxHp+=5; progress.hp=progress.maxHp;
    if(progress.level===3 || progress.level===5) progress.dice = Math.min(5, progress.dice+1);
  }
  if(combat.elite || combat.boss || Math.random()<0.55){ const l=lootItem(); equip(l); alert("戰利品："+l.name); }
  completeNode(currentId);
}
const EVENTS = [
  {title:"斷橋",body:"山路斷橋搖搖欲墜。需要「防禦」稳住過橋。",need:"defense",ok:"安全過橋，撿到金幣。",bad:"摔傷了。",dmg:5,loot:false},
  {title:"鎖上的古墳",body:"石門要用「攻擊」撬開。",need:"attack",ok:"發現舊兵器。",bad:"機關觸發，你先受傷。",dmg:4,loot:true},
  {title:"受傷旅人",body:"用「回復」為他包紮。",need:"heal",ok:"他送你圓盾。",bad:"他逃走，你也受傷。",dmg:3,loot:true},
  {title:"霧中岔路",body:"需要「轉身」辨明來路。",need:"turn",ok:"抄近路找到殘跡。",bad:"被毒蟲咬傷。",dmg:4,loot:false},
  {title:"崩塌棧道",body:"必須「移動」搶過木板。",need:"move",ok:"躍過斷口，拾到金幣。",bad:"手臂受傷。",dmg:4,loot:false}
];
function startEvent(){ phase="event"; eventDef = Object.assign({}, pick(EVENTS), {log:""}); eventDone=false; render(); }
function rollEvent(){
  const r = pick(dieFaces());
  const ok = r===eventDef.need || (eventDef.need==="attack" && r==="heavy");
  eventDef.log = "擲出：" + FACE_ZH[r] + "\n\n" + (ok?eventDef.ok:eventDef.bad);
  if(ok){
    if(eventDef.loot){
      const l = eventDef.title.indexOf("旅人")>=0 ? {id:"shield",name:"圓盾",bonus:0,upgrade:"defense",upN:1,shield:true} : lootItem();
      equip(l);
    } else progress.gold += 5;
  } else {
    progress.hp = Math.max(0, progress.hp - eventDef.dmg);
    if(progress.hp<=0){ phase="gameover"; render(); return; }
  }
  eventDone = true; render();
}
phase="title"; resetProgress(); render();
""")

parts.append("</" + "script>" + chr(10) + "</body>" + chr(10) + "</html>" + chr(10))
out = "".join(parts)
Path("/workspace/mumei-prototype/web-preview/index.html").write_text(out, encoding="utf-8")
print("wrote html", len(out))
