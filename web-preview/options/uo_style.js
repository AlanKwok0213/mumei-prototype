// UO-style terrain variants (preview only): ?style=uo (A: hand-painted miniature overworld) | ?style=uomap (B: continent overview).
// No parameter = original terrain and look, unchanged.
(() => {
  const st = (new URLSearchParams(location.search).get("style") || "").toLowerCase();
  const files = {uo: "open_map_terrain_uo.png", uomap: "open_map_terrain_uomap.png"};
  if (!files[st]) return;
  document.body.classList.add("style-" + st);
  const link = document.createElement("link");
  link.rel = "stylesheet"; link.href = "uo_style.css";
  document.head.appendChild(link);
  document.getElementById("terrain").src = files[st];
})();
