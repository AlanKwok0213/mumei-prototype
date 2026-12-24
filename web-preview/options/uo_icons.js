// UO-style node icons (preview only): ?icons=uo swaps the charcoal shield badges for original heraldic
// gold-rimmed banner crests with painted emblems (nodes, unknown "?", dragon Boss, bottom legend).
// Works on the original terrain (no ?style needed). Without ?icons=uo nothing changes.
(() => {
  const q = (new URLSearchParams(location.search).get("icons") || "").toLowerCase();
  if (q !== "uo") return;
  document.body.classList.add("icons-uo");
  const MAP = {
    "icons_emblem/badge_start.png": "icons_uo/badge_start.png",
    "icons_emblem/badge_battle.png": "icons_uo/badge_battle.png",
    "icons_emblem/badge_elite.png": "icons_uo/badge_elite.png",
    "icons_emblem/badge_chest.png": "icons_uo/badge_chest.png",
    "icons_emblem/badge_shop.png": "icons_uo/badge_shop.png",
    "icons_emblem/badge_rest.png": "icons_uo/badge_rest.png",
    "icons_emblem/badge_event.png": "icons_uo/badge_event.png",
    "icons_emblem/badge_unknown.png": "icons_uo/badge_unknown.png",
    "icons_emblem/badge_boss_dragon_close.png": "icons_uo/badge_boss_dragon_close.png"
  };
  const swap = (el) => {
    if (el.tagName !== "IMG") return;
    const s = el.getAttribute("src");
    if (MAP[s]) el.setAttribute("src", MAP[s]);
  };
  const scan = (root) => { if (root.querySelectorAll) root.querySelectorAll("img").forEach(swap); swap(root); };
  new MutationObserver(muts => {
    for (const m of muts) {
      if (m.type === "attributes") swap(m.target);
      else m.addedNodes.forEach(scan);
    }
  }).observe(document.body, {subtree: true, childList: true, attributes: true, attributeFilter: ["src"]});
  scan(document.body);
  // the Boss inner red glow is masked by the Boss badge image; keep the mask on the new badge
  const fixMasks = () => document.querySelectorAll(".iglow").forEach(g => {
    for (const p of ["maskImage", "webkitMaskImage"]) {
      const v = g.style[p] || "";
      for (const k in MAP) if (v.includes(k)) g.style[p] = v.replace(k, MAP[k]);
    }
  });
  new MutationObserver(fixMasks).observe(document.body, {subtree: true, childList: true, attributes: true, attributeFilter: ["style", "src"]});
  fixMasks();
})();
