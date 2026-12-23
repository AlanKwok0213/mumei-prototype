using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace Mumei
{
    /// <summary>
    /// Painted "野外路線" map scene (v2): illustrated medallion nodes, dotted painted routes,
    /// samurai in warm foreground light, parchment scroll and banner.
    /// Layout uses a 1280x720 design space (x right, y down) and converts to canvas coordinates,
    /// matching web-preview/index.html so both look the same.
    /// </summary>
    public static class PaintedMapView
    {
        const float DesignW = 1280f;
        const float DesignH = 720f;
        static readonly float[] ColumnX = { 250f, 420f, 590f, 760f, 930f, 1100f };
        const float CenterY = 352f;
        const float RowGap = 118f;
        const float NodeSize = 84f;
        const float BossSize = 104f;

        static readonly Color Ink = new Color(0.965f, 0.906f, 0.757f);
        static readonly Color ParchmentInk = new Color(0.231f, 0.149f, 0.078f);
        static readonly Color ParchmentInkSoft = new Color(0.353f, 0.235f, 0.118f);

        static Vector2 ToCanvas(float x, float y)
        {
            return new Vector2(x - DesignW * 0.5f, DesignH * 0.5f - y);
        }

        public static string NodeSpriteName(NodeType t)
        {
            switch (t)
            {
                case NodeType.Battle: return "node_battle";
                case NodeType.Elite: return "node_elite";
                case NodeType.Chest: return "node_chest";
                case NodeType.Shop: return "node_shop";
                case NodeType.Rest: return "node_rest";
                case NodeType.Event: return "node_event";
                case NodeType.Boss: return "node_boss";
                default: return "node_battle";
            }
        }

        public static string NodeLabel(NodeType t)
        {
            switch (t)
            {
                case NodeType.Battle: return "戰";
                case NodeType.Elite: return "精";
                case NodeType.Chest: return "箱";
                case NodeType.Shop: return "店";
                case NodeType.Rest: return "息";
                case NodeType.Event: return "探";
                case NodeType.Boss: return "王";
                default: return "?";
            }
        }

        /// <summary>Builds the whole painted map under root. onClick receives the node id.</summary>
        public static void Build(Transform root, List<MapNode> nodes, int currentId, PlayerProgress progress,
            System.Func<string, Sprite> loadSprite, System.Action<int> onClick)
        {
            // ---- layout ----
            var byCol = new Dictionary<int, List<MapNode>>();
            foreach (var n in nodes)
            {
                if (!byCol.ContainsKey(n.Column)) byCol[n.Column] = new List<MapNode>();
                byCol[n.Column].Add(n);
            }
            var pos = new Dictionary<int, Vector2>();
            foreach (var kv in byCol)
            {
                var col = kv.Value;
                col.Sort((a, b) => a.Row.CompareTo(b.Row));
                int c = kv.Key;
                float x = (c >= 0 && c < ColumnX.Length) ? ColumnX[c] : 250f + c * 170f;
                for (int i = 0; i < col.Count; i++)
                {
                    float y = CenterY + (i - (col.Count - 1) * 0.5f) * RowGap;
                    pos[col[i].Id] = new Vector2(x, y);
                }
            }

            MapNode cur = null;
            foreach (var n in nodes) if (n.Id == currentId) cur = n;

            // ---- overlays ----
            var vignette = MakeImage(root, "Vignette", loadSprite("map_vignette"), Vector2.zero, new Vector2(DesignW, DesignH));
            vignette.raycastTarget = false;
            var shade = MakeImage(root, "BottomShade", loadSprite("map_bottomshade"), ToCanvas(DesignW * 0.5f, DesignH - 46f), new Vector2(DesignW, 92f));
            shade.raycastTarget = false;

            // ---- routes ----
            var dot = loadSprite("map_dot");
            foreach (var a in nodes)
            {
                foreach (var nid in a.NextIds)
                {
                    MapNode b = null;
                    foreach (var m in nodes) if (m.Id == nid) b = m;
                    if (b == null || !pos.ContainsKey(a.Id) || !pos.ContainsKey(b.Id)) continue;
                    bool hot = cur != null && a.Id == currentId && (b.Available || !cur.Cleared);
                    bool walked = a.Cleared && b.Cleared;
                    DrawRoute(root, dot, pos[a.Id], pos[b.Id], hot, walked);
                }
            }

            // ---- nodes ----
            var glowSprite = loadSprite("map_glow");
            foreach (var n in nodes)
            {
                if (!pos.ContainsKey(n.Id)) continue;
                Vector2 p = pos[n.Id];
                bool isCur = cur != null && n.Id == currentId && !n.Cleared;
                bool open = n.Available && !isCur;
                float size = n.Type == NodeType.Boss ? BossSize : NodeSize;

                if (isCur || open)
                {
                    float gs = isCur ? size * 2.1f : size * 1.9f;
                    var glow = MakeImage(root, "Glow" + n.Id, glowSprite, ToCanvas(p.x, p.y), new Vector2(gs, gs));
                    glow.color = new Color(1f, 0.82f, 0.45f, isCur ? 0.85f : 0.7f);
                    glow.raycastTarget = false;
                }

                var img = MakeImage(root, "Node" + n.Id, loadSprite(NodeSpriteName(n.Type)), ToCanvas(p.x, p.y), new Vector2(size, size));
                img.preserveAspect = true;
                if (n.Cleared) img.color = new Color(0.72f, 0.68f, 0.60f, 1f);
                else if (isCur || open) img.color = Color.white;
                else img.color = new Color(0.74f, 0.72f, 0.70f, 1f);

                var btn = img.gameObject.AddComponent<Button>();
                btn.targetGraphic = img;
                btn.transition = Selectable.Transition.None;
                btn.interactable = n.Available;
                int id = n.Id;
                btn.onClick.AddListener(() => onClick(id));

                // label plate
                string label = NodeLabel(n.Type);
                float ly = p.y + size * 0.5f + 8f;
                var plate = MakeImage(root, "LblPlate" + n.Id, null, ToCanvas(p.x, ly), new Vector2(32f, 22f));
                plate.color = new Color(0.11f, 0.063f, 0.035f, n.Available || n.Cleared || isCur ? 0.78f : 0.62f);
                plate.raycastTarget = false;
                var lt = MakeText(root, "Lbl" + n.Id, 15, TextAnchor.MiddleCenter, ToCanvas(p.x, ly), new Vector2(40f, 22f), label);
                lt.fontStyle = FontStyle.Bold;
                lt.color = new Color(Ink.r, Ink.g, Ink.b, n.Available || n.Cleared || isCur ? 1f : 0.8f);
            }

            // ---- current position tag ----
            if (cur != null && pos.ContainsKey(cur.Id))
            {
                Vector2 p = pos[cur.Id];
                float top = p.y - (cur.Type == NodeType.Boss ? BossSize : NodeSize) * 0.5f - 8f;
                var tag = MakeImage(root, "HereTag", null, ToCanvas(p.x, top - 12f), new Vector2(84f, 24f));
                tag.color = new Color(0.97f, 0.82f, 0.50f, 0.96f);
                tag.raycastTarget = false;
                var tt = MakeText(root, "HereText", 14, TextAnchor.MiddleCenter, ToCanvas(p.x, top - 12f), new Vector2(90f, 24f), "目前位置");
                tt.color = new Color(0.227f, 0.133f, 0.031f);
                tt.fontStyle = FontStyle.Bold;
                var ol = tt.GetComponent<Outline>();
                if (ol != null) ol.enabled = false;
            }

            // ---- samurai with warm light ----
            var glowBig = MakeImage(root, "HeroGlow", glowSprite, ToCanvas(131f, 605f), new Vector2(330f, 290f));
            glowBig.color = new Color(1f, 0.7f, 0.35f, 0.55f);
            glowBig.raycastTarget = false;
            var pool = MakeImage(root, "HeroPool", glowSprite, ToCanvas(131f, 698f), new Vector2(230f, 60f));
            pool.color = new Color(1f, 0.75f, 0.4f, 0.6f);
            pool.raycastTarget = false;
            var hero = MakeImage(root, "HeroSamurai", loadSprite("samurai_map"), ToCanvas(135f, 603f), new Vector2(262f, 226f));
            hero.preserveAspect = true;
            hero.raycastTarget = false;

            // ---- title ----
            var title = MakeText(root, "MapTitle", 40, TextAnchor.UpperLeft, ToCanvas(34f + 250f, 18f + 26f), new Vector2(500f, 56f), "野外路線");
            title.fontStyle = FontStyle.Bold;
            title.color = Ink;
            var sub = MakeText(root, "MapSub", 15, TextAnchor.UpperLeft, ToCanvas(36f + 250f, 70f + 10f), new Vector2(500f, 24f), "無銘之途　・　第一區域");
            sub.color = new Color(0.91f, 0.827f, 0.627f);

            // ---- status banner ----
            var banner = MakeImage(root, "Banner", loadSprite("map_banner"), Vector2.zero, new Vector2(640f, 44f));
            banner.raycastTarget = false;
            var bannerText = MakeText(root, "BannerText", 15, TextAnchor.MiddleRight, Vector2.zero, new Vector2(620f, 44f), "");
            bannerText.color = new Color(0.953f, 0.902f, 0.784f);
            // right aligned: banner right edge at 1280-28
            banner.rectTransform.anchoredPosition = ToCanvas(DesignW - 28f - 320f, 22f + 22f);
            bannerText.rectTransform.anchoredPosition = ToCanvas(DesignW - 28f - 22f - 310f, 22f + 22f);
            var ticker = bannerText.gameObject.AddComponent<PaintedMapStatusTicker>();
            ticker.Init(bannerText, progress);

            // ---- parchment scroll ----
            float sx = DesignW * 0.5f + 75f;
            float sy = DesignH - 14f - 30f;
            var scroll = MakeImage(root, "Scroll", loadSprite("map_scroll"), ToCanvas(sx, sy), new Vector2(760f, 62f));
            scroll.raycastTarget = false;
            var rl = MakeImage(root, "RollerL", loadSprite("map_roller"), ToCanvas(sx - 380f, sy), new Vector2(18f, 74f));
            rl.raycastTarget = false;
            var rr = MakeImage(root, "RollerR", loadSprite("map_roller"), ToCanvas(sx + 380f, sy), new Vector2(18f, 74f));
            rr.raycastTarget = false;
            string curTitle = cur != null ? cur.TitleZh : "";
            var h = MakeText(root, "ScrollHead", 17, TextAnchor.MiddleCenter, ToCanvas(sx, sy - 11f), new Vector2(720f, 24f), "目前：" + curTitle);
            h.fontStyle = FontStyle.Bold;
            h.color = ParchmentInk;
            var d = MakeText(root, "ScrollDesc", 14, TextAnchor.MiddleCenter, ToCanvas(sx, sy + 12f), new Vector2(720f, 22f), "選擇下一站 — 發亮嘅徽章係可以去嘅路線");
            d.color = ParchmentInkSoft;
            foreach (var t in new[] { h, d })
            {
                var ol = t.GetComponent<Outline>();
                if (ol != null) ol.enabled = false;
            }
        }

        static void DrawRoute(Transform root, Sprite dot, Vector2 a, Vector2 b, bool hot, bool walked)
        {
            // cubic bezier with control points (mx, ay) and (mx, by), as in the web preview
            float mx = (a.x + b.x) * 0.5f;
            Vector2 p0 = a, p1 = new Vector2(mx, a.y), p2 = new Vector2(mx, b.y), p3 = b;
            const int samples = 80;
            var pts = new Vector2[samples + 1];
            var dist = new float[samples + 1];
            for (int i = 0; i <= samples; i++)
            {
                float t = i / (float)samples;
                float u = 1f - t;
                pts[i] = u * u * u * p0 + 3f * u * u * t * p1 + 3f * u * t * t * p2 + t * t * t * p3;
                if (i > 0) dist[i] = dist[i - 1] + Vector2.Distance(pts[i], pts[i - 1]);
            }
            float spacing = 13f;
            float dotSize = hot ? 7f : 6f;
            // v3: ink-dark dots on the light parchment map board
            Color c = hot ? new Color(0.659f, 0.196f, 0.102f, 1f) : walked ? new Color(0.420f, 0.227f, 0.078f, 1f) : new Color(0.290f, 0.165f, 0.071f, 0.9f);
            float next = spacing * 0.5f;
            for (int i = 0; i <= samples; i++)
            {
                if (dist[i] + 0.001f < next) continue;
                next += spacing;
                Vector2 p = pts[i];
                // skip dots hidden under medallions
                if (Vector2.Distance(p, a) < NodeSize * 0.5f || Vector2.Distance(p, b) < NodeSize * 0.5f) continue;
                var shadow = MakeImage(root, "RouteShadow", dot, ToCanvas(p.x + 1f, p.y + 1.5f), new Vector2(dotSize + 4f, dotSize + 4f));
                shadow.color = new Color(1f, 0.925f, 0.745f, 0.55f); // pale halo so ink dots read on parchment
                shadow.raycastTarget = false;
                if (hot)
                {
                    var g = MakeImage(root, "RouteGlow", dot, ToCanvas(p.x, p.y), new Vector2(dotSize + 8f, dotSize + 8f));
                    g.color = new Color(1f, 0.78f, 0.43f, 0.45f);
                    g.raycastTarget = false;
                }
                var d = MakeImage(root, "RouteDot", dot, ToCanvas(p.x, p.y), new Vector2(dotSize, dotSize));
                d.color = c;
                d.raycastTarget = false;
            }
        }

        static Image MakeImage(Transform parent, string name, Sprite sprite, Vector2 pos, Vector2 size)
        {
            var go = new GameObject(name);
            go.transform.SetParent(parent, false);
            var img = go.AddComponent<Image>();
            img.sprite = sprite;
            img.rectTransform.sizeDelta = size;
            img.rectTransform.anchoredPosition = pos;
            return img;
        }

        static Text MakeText(Transform parent, string name, int size, TextAnchor anchor, Vector2 pos, Vector2 sizeDelta, string msg)
        {
            var go = new GameObject(name);
            go.transform.SetParent(parent, false);
            var t = go.AddComponent<Text>();
            t.font = UiUtil.DefaultFont();
            t.fontSize = size;
            t.alignment = anchor;
            t.horizontalOverflow = HorizontalWrapMode.Overflow;
            t.verticalOverflow = VerticalWrapMode.Overflow;
            t.text = msg;
            t.raycastTarget = false;
            t.rectTransform.sizeDelta = sizeDelta;
            t.rectTransform.anchoredPosition = pos;
            var outline = go.AddComponent<Outline>();
            outline.effectColor = new Color(0, 0, 0, 0.85f);
            outline.effectDistance = new Vector2(1.5f, -1.5f);
            return t;
        }
    }

    /// <summary>Keeps the painted map status banner in sync with player progress.</summary>
    public class PaintedMapStatusTicker : MonoBehaviour
    {
        Text _text;
        PlayerProgress _progress;

        public void Init(Text text, PlayerProgress progress)
        {
            _text = text;
            _progress = progress;
            Refresh();
        }

        void Update()
        {
            Refresh();
        }

        void Refresh()
        {
            if (_text == null || _progress == null) return;
            _text.text = _progress.HeroNameZh + "　Lv." + _progress.Level +
                "　HP " + _progress.Hp + "/" + _progress.MaxHp +
                "　金幣 " + _progress.Gold +
                "　骰×" + _progress.DiceCount +
                "　武器：" + (_progress.Weapon != null ? _progress.Weapon.NameZh : "無");
        }
    }
}
