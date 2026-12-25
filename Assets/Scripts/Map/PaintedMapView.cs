using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace Mumei
{
    /// <summary>
    /// "野外路線" map scene, v5 (scattered node positions, straight diagonal routes; v4 style): dark illustrated top-down map board, small glowing circular markers
    /// (blue-white glow, type glyph inside), solid yellow arrow routes, small place-name labels under markers,
    /// dark status strip. No character standing on the map.
    /// Layout uses a 1280x720 design space (x right, y down) and converts to canvas coordinates,
    /// matching web-preview/index.html so both look the same.
    /// NOTE: not compiled yet (Unity is not installed on the build machine).
    /// </summary>
    public static class PaintedMapView
    {
        const float DesignW = 1280f;
        const float DesignH = 720f;
        // marker sprites are 128px with the disc about 62% of the width; these are the drawn image sizes
        const float NodeSize = 46f;
        const float BossSize = 58f;

        static readonly Color Ink = new Color(0.945f, 0.902f, 0.784f);
        static readonly Color LabelInk = new Color(0.937f, 0.890f, 0.761f);
        static readonly Color StripInk = new Color(0.925f, 0.875f, 0.749f);
        static readonly Color StripInkSoft = new Color(0.788f, 0.733f, 0.596f);

        static readonly Color RouteYellow = new Color(0.851f, 0.761f, 0.227f, 0.82f);
        static readonly Color RouteWalked = new Color(0.949f, 0.863f, 0.333f, 0.95f);
        static readonly Color RouteHot = new Color(1f, 0.914f, 0.310f, 1f);
        static readonly Color RouteShadow = new Color(0f, 0f, 0f, 0.75f);

        static Vector2 ToCanvas(float x, float y)
        {
            return new Vector2(x - DesignW * 0.5f, DesignH * 0.5f - y);
        }

        static float MarkerRadius(NodeType t)
        {
            return (t == NodeType.Boss ? BossSize : NodeSize) * 0.5f;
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

        static string GlyphSpriteName(NodeType t)
        {
            switch (t)
            {
                case NodeType.Battle: return "glyph_battle";
                case NodeType.Elite: return "glyph_elite";
                case NodeType.Chest: return "glyph_chest";
                case NodeType.Shop: return "glyph_shop";
                case NodeType.Rest: return "glyph_rest";
                case NodeType.Event: return "glyph_event";
                case NodeType.Boss: return "glyph_boss";
                default: return "glyph_battle";
            }
        }

        /// <summary>Short place-name shown under each marker, like labels on a map board.</summary>
        public static string PlaceName(MapNode n)
        {
            if (n.Column == 0) return "出發・林緣";
            switch (n.Type)
            {
                case NodeType.Battle: return "野盜營地";
                case NodeType.Elite: return "鐵面侍";
                case NodeType.Chest: return "殘跡寶箱";
                case NodeType.Shop: return "流浪商人";
                case NodeType.Rest: return "篝火";
                case NodeType.Event: return "迷霧岔路";
                case NodeType.Boss: return n.TitleZh;
                default: return n.TitleZh;
            }
        }

        /// <summary>Builds the whole map under root. onClick receives the node id.</summary>
        public static void Build(Transform root, List<MapNode> nodes, int currentId, PlayerProgress progress,
            System.Func<string, Sprite> loadSprite, System.Action<int> onClick)
        {
            // ---- layout: v5 scattered positions (not left-to-right columns) ----
            var pos = ScatterLayout(nodes);

            MapNode cur = null;
            foreach (var n in nodes) if (n.Id == currentId) cur = n;

            // ---- overlays ----
            var vignette = MakeImage(root, "Vignette", loadSprite("map_vignette"), Vector2.zero, new Vector2(DesignW, DesignH));
            vignette.raycastTarget = false;
            var shade = MakeImage(root, "BottomShade", loadSprite("map_bottomshade"), ToCanvas(DesignW * 0.5f, DesignH - 46f), new Vector2(DesignW, 92f));
            shade.raycastTarget = false;

            // ---- routes: solid yellow lines with arrow heads ----
            var line = loadSprite("map_line");
            var arrow = loadSprite("map_arrow");
            foreach (var a in nodes)
            {
                foreach (var nid in a.NextIds)
                {
                    MapNode b = null;
                    foreach (var m in nodes) if (m.Id == nid) b = m;
                    if (b == null || !pos.ContainsKey(a.Id) || !pos.ContainsKey(b.Id)) continue;
                    bool hot = cur != null && a.Id == currentId && (b.Available || !cur.Cleared);
                    bool walked = a.Cleared && b.Cleared;
                    DrawArrowRoute(root, line, arrow, pos[a.Id], pos[b.Id], MarkerRadius(a.Type), MarkerRadius(b.Type), hot, walked);
                }
            }

            // ---- nodes: small glowing circular markers ----
            var marker = loadSprite("map_marker");
            var glowSprite = loadSprite("map_glow");
            foreach (var n in nodes)
            {
                if (!pos.ContainsKey(n.Id)) continue;
                Vector2 p = pos[n.Id];
                bool isCur = cur != null && n.Id == currentId;
                bool hidden = !isCur && !n.Available && !n.Cleared;
                bool open = n.Available && !isCur;
                float size = n.Type == NodeType.Boss ? BossSize : NodeSize;

                if (isCur || open)
                {
                    float gs = size * (isCur ? 2.2f : 1.9f);
                    var glow = MakeImage(root, "Glow" + n.Id, glowSprite, ToCanvas(p.x, p.y), new Vector2(gs, gs));
                    glow.color = new Color(0.55f, 0.78f, 1f, isCur ? 0.55f : 0.42f);
                    glow.raycastTarget = false;
                }

                Color tint = n.Cleared ? new Color(0.75f, 0.72f, 0.66f, 1f)
                    : (isCur || open) ? Color.white
                    : new Color(0.62f, 0.62f, 0.64f, 1f);

                var img = MakeImage(root, "Node" + n.Id, marker, ToCanvas(p.x, p.y), new Vector2(size, size));
                img.preserveAspect = true;
                img.color = tint;

                var glyph = MakeImage(root, "Glyph" + n.Id, loadSprite(hidden ? "glyph_event" : GlyphSpriteName(n.Type)), ToCanvas(p.x, p.y), new Vector2(size, size));
                glyph.preserveAspect = true;
                glyph.raycastTarget = false;
                glyph.color = n.Type == NodeType.Boss ? new Color(tint.r, tint.g * 0.72f, tint.b * 0.62f, 1f) : tint;

                var btn = img.gameObject.AddComponent<Button>();
                btn.targetGraphic = img;
                btn.transition = Selectable.Transition.None;
                btn.interactable = n.Available;
                int id = n.Id;
                btn.onClick.AddListener(() => onClick(id));

                // place-name label under the marker
                float ly = p.y + MarkerRadius(n.Type) + 9f;
                var lt = MakeText(root, "Lbl" + n.Id, 14, TextAnchor.MiddleCenter, ToCanvas(p.x, ly), new Vector2(120f, 20f), hidden ? "？" : PlaceName(n));
                lt.fontStyle = FontStyle.Bold;
                float la = (n.Available || n.Cleared || isCur) ? 1f : 0.62f;
                lt.color = new Color(LabelInk.r, LabelInk.g, LabelInk.b, la);
            }

            // ---- current position tag ----
            if (cur != null && pos.ContainsKey(cur.Id))
            {
                Vector2 p = pos[cur.Id];
                float top = p.y - MarkerRadius(cur.Type) - 8f;
                var tag = MakeImage(root, "HereTag", null, ToCanvas(p.x, top - 12f), new Vector2(84f, 24f));
                tag.color = new Color(0.80f, 0.89f, 0.98f, 0.96f);
                tag.raycastTarget = false;
                var tt = MakeText(root, "HereText", 14, TextAnchor.MiddleCenter, ToCanvas(p.x, top - 12f), new Vector2(90f, 24f), "目前位置");
                tt.color = new Color(0.114f, 0.137f, 0.188f);
                tt.fontStyle = FontStyle.Bold;
                var ol = tt.GetComponent<Outline>();
                if (ol != null) ol.enabled = false;
            }

            // ---- title ----
            var title = MakeText(root, "MapTitle", 40, TextAnchor.UpperLeft, ToCanvas(34f + 250f, 18f + 26f), new Vector2(500f, 56f), "野外路線");
            title.fontStyle = FontStyle.Bold;
            title.color = Ink;
            var sub = MakeText(root, "MapSub", 15, TextAnchor.UpperLeft, ToCanvas(36f + 250f, 70f + 10f), new Vector2(500f, 24f), $"{progress.Banner}　・　第 {progress.CurrentAct} 區域　・　已走 {progress.Turns} 回合");
            sub.color = new Color(0.804f, 0.749f, 0.604f);

            // ---- status banner ----
            var banner = MakeImage(root, "Banner", loadSprite("map_banner"), Vector2.zero, new Vector2(640f, 44f));
            banner.raycastTarget = false;
            var bannerText = MakeText(root, "BannerText", 15, TextAnchor.MiddleRight, Vector2.zero, new Vector2(620f, 44f), "");
            bannerText.color = new Color(0.953f, 0.902f, 0.784f);
            banner.rectTransform.anchoredPosition = ToCanvas(DesignW - 28f - 320f, 22f + 22f);
            bannerText.rectTransform.anchoredPosition = ToCanvas(DesignW - 28f - 22f - 310f, 22f + 22f);
            var ticker = bannerText.gameObject.AddComponent<PaintedMapStatusTicker>();
            ticker.Init(bannerText, progress);

            // ---- dark bottom strip ----
            float sx = DesignW * 0.5f;
            float sy = DesignH - 14f - 30f;
            var strip = MakeImage(root, "BottomStrip", null, ToCanvas(sx, sy), new Vector2(600f, 60f));
            strip.color = new Color(0.06f, 0.055f, 0.045f, 0.92f);
            strip.raycastTarget = false;
            var l1 = MakeImage(root, "StripLineTop", line, ToCanvas(sx, sy - 30f), new Vector2(600f, 1.5f));
            l1.color = new Color(0.769f, 0.667f, 0.431f, 0.6f);
            l1.raycastTarget = false;
            var l2 = MakeImage(root, "StripLineBottom", line, ToCanvas(sx, sy + 30f), new Vector2(600f, 1.5f));
            l2.color = new Color(0.769f, 0.667f, 0.431f, 0.6f);
            l2.raycastTarget = false;
            string curTitle = cur != null ? cur.TitleZh : "";
            var h = MakeText(root, "StripHead", 17, TextAnchor.MiddleCenter, ToCanvas(sx, sy - 11f), new Vector2(580f, 24f), "目前：" + curTitle);
            h.fontStyle = FontStyle.Bold;
            h.color = StripInk;
            var d = MakeText(root, "StripDesc", 14, TextAnchor.MiddleCenter, ToCanvas(sx, sy + 12f), new Vector2(580f, 22f), cur != null && !cur.Cleared ? "點擊目前位置，開始戰鬥" : "選擇下一站 — 黃色箭嘴指向可以去嘅地點");
            d.color = StripInkSoft;
        }

        // ---- v5: scattered map positions (seeded, stable for one map) ----
        static readonly Vector2[] ScatterSlots = {
            new Vector2(150f,300f), new Vector2(175f,500f), new Vector2(215f,165f), new Vector2(290f,395f), new Vector2(320f,575f),
            new Vector2(385f,235f), new Vector2(430f,455f), new Vector2(475f,135f), new Vector2(520f,320f), new Vector2(560f,555f),
            new Vector2(610f,215f), new Vector2(660f,430f), new Vector2(710f,150f), new Vector2(745f,320f), new Vector2(790f,540f),
            new Vector2(840f,230f), new Vector2(885f,415f), new Vector2(930f,140f), new Vector2(975f,305f), new Vector2(1010f,540f),
            new Vector2(1065f,210f), new Vector2(1105f,420f), new Vector2(1150f,560f), new Vector2(1130f,150f), new Vector2(990f,455f),
            new Vector2(600f,480f), new Vector2(250f,280f), new Vector2(700f,560f), new Vector2(470f,560f), new Vector2(360f,150f)
        };
        const int ScatterIterations = 2500;

        // cache so re-opening the same map keeps the same positions
        static List<MapNode> _scatterCacheNodes;
        static uint _scatterCacheSeed;
        static Dictionary<int, Vector2> _scatterCache;

        /// <summary>mulberry32 PRNG, same sequence as the web preview, so both place nodes identically.</summary>
        sealed class Mulberry32
        {
            uint a;
            public Mulberry32(uint seed) { a = seed; }
            public int NextInt(int n) { return (int)System.Math.Floor(NextDouble() * n); }
            public double NextDouble()
            {
                unchecked
                {
                    a = a + 0x6D2B79F5u;
                    uint t = (a ^ (a >> 15)) * (1u | a);
                    t = (t + ((t ^ (t >> 7)) * (61u | t))) ^ t;
                    return (t ^ (t >> 14)) / 4294967296.0;
                }
            }
        }

        static uint HashMix(uint h, uint v)
        {
            unchecked { return (h ^ v) * 16777619u; }
        }

        static uint GraphSeed(List<MapNode> nodes)
        {
            unchecked
            {
                uint h = 2166136261u;
                foreach (var n in nodes)
                {
                    int typeLen = n.Type.ToString().Length;
                    h = HashMix(h, (uint)(n.Id * 31 + n.Column * 7 + typeLen));
                    foreach (var b in n.NextIds) h = HashMix(h, (uint)(b + 1));
                }
                return h ^ 0x5bd1e995u;
            }
        }

        static float LabelWidth(MapNode n)
        {
            return PlaceName(n).Length * 15f;
        }

        struct Box { public float x0, y0, x1, y1; }

        static Box[] NodeBoxes(MapNode n, Vector2 p)
        {
            float r = n.Type == NodeType.Boss ? 24f : 19f;
            float w = LabelWidth(n);
            return new[] {
                new Box { x0 = p.x - r - 4f, y0 = p.y - r - 4f, x1 = p.x + r + 4f, y1 = p.y + r + 4f },
                new Box { x0 = p.x - w * 0.5f - 3f, y0 = p.y + r - 2f, x1 = p.x + w * 0.5f + 3f, y1 = p.y + r + 20f }
            };
        }

        static bool BoxOverlap(Box a, Box b)
        {
            return !(a.x1 <= b.x0 || b.x1 <= a.x0 || a.y1 <= b.y0 || b.y1 <= a.y0);
        }

        static bool SegHitsBox(Vector2 a, Vector2 b, Box box)
        {
            for (int i = 0; i <= 24; i++)
            {
                float t = i / 24f;
                float x = a.x + (b.x - a.x) * t, y = a.y + (b.y - a.y) * t;
                if (box.x0 <= x && x <= box.x1 && box.y0 <= y && y <= box.y1) return true;
            }
            return false;
        }

        static bool Ccw(Vector2 a, Vector2 b, Vector2 c)
        {
            return (c.y - a.y) * (b.x - a.x) > (b.y - a.y) * (c.x - a.x);
        }

        static bool SegsCross(int ia, int ib, int ic, int id, Vector2 a, Vector2 b, Vector2 c, Vector2 d)
        {
            if (ia == ic || ia == id || ib == ic || ib == id) return false;
            return Ccw(a, c, d) != Ccw(b, c, d) && Ccw(a, b, c) != Ccw(a, b, d);
        }

        static float ScatterEnergy(List<MapNode> nodes, Dictionary<int, Vector2> P, List<int[]> edges)
        {
            float E = 0f;
            var B = new Dictionary<int, Box[]>();
            foreach (var n in nodes) B[n.Id] = NodeBoxes(n, P[n.Id]);
            for (int i = 0; i < nodes.Count; i++)
                for (int j = i + 1; j < nodes.Count; j++)
                {
                    int a = nodes[i].Id, b = nodes[j].Id;
                    float d = Vector2.Distance(P[a], P[b]);
                    if (d < 118f) E += (118f - d) * 20f;
                    if (d < 150f) E += (150f - d) * 0.6f;
                    foreach (var b1 in B[a]) foreach (var b2 in B[b]) if (BoxOverlap(b1, b2)) E += 400f;
                }
            foreach (var e in edges)
            {
                int a = e[0], b = e[1];
                float L = Vector2.Distance(P[a], P[b]);
                if (L > 330f) E += (L - 330f) * 1.5f;
                if (L > 420f) E += (L - 420f) * 3f;
                if (L < 130f) E += (130f - L) * 2f;
                foreach (var m in nodes)
                {
                    if (m.Id == a || m.Id == b) continue;
                    foreach (var bx in B[m.Id]) if (SegHitsBox(P[a], P[b], bx)) E += 350f;
                }
            }
            for (int i = 0; i < edges.Count; i++)
                for (int j = i + 1; j < edges.Count; j++)
                {
                    int a = edges[i][0], b = edges[i][1], c = edges[j][0], d = edges[j][1];
                    if (SegsCross(a, b, c, d, P[a], P[b], P[c], P[d])) E += 90f;
                }
            float ymin = float.MaxValue, ymax = float.MinValue;
            foreach (var n in nodes) { ymin = Mathf.Min(ymin, P[n.Id].y); ymax = Mathf.Max(ymax, P[n.Id].y); }
            if (ymax - ymin < 380f) E += (380f - (ymax - ymin)) * 2f;
            foreach (var n in nodes)
                foreach (var bx in B[n.Id])
                    if (bx.x0 < 40f || bx.x1 > 1240f || bx.y0 < 118f || bx.y1 > 612f) E += 500f;
            return E;
        }

        /// <summary>Places nodes on irregular, scattered slots (not columns), seeded by the graph.</summary>
        static Dictionary<int, Vector2> ScatterLayout(List<MapNode> nodes)
        {
            uint seed = GraphSeed(nodes);
            if (_scatterCache != null && _scatterCacheNodes == nodes && _scatterCacheSeed == seed)
                return new Dictionary<int, Vector2>(_scatterCache);

            var rng = new Mulberry32(seed);
            var edges = new List<int[]>();
            foreach (var a in nodes) foreach (var b in a.NextIds) edges.Add(new[] { a.Id, b });
            var slots = ScatterSlots;

            MapNode start = nodes[0], boss = null;
            foreach (var n in nodes) if (n.Column == 0) { start = n; break; }
            foreach (var n in nodes) if (n.Type == NodeType.Boss) { boss = n; break; }

            var left = new List<int>(); var right = new List<int>();
            for (int i = 0; i < slots.Length; i++)
            {
                if (slots[i].x < 260f) left.Add(i);
                if (slots[i].x > 1080f) right.Add(i);
            }
            var A = new Dictionary<int, int>();
            A[start.Id] = left[rng.NextInt(left.Count)];
            if (boss != null && boss.Id != start.Id) A[boss.Id] = right[rng.NextInt(right.Count)];
            var used0 = new HashSet<int>(A.Values);
            var free = new List<int>();
            for (int i = 0; i < slots.Length; i++) if (!used0.Contains(i)) free.Add(i);
            for (int i = free.Count - 1; i > 0; i--) { int j = rng.NextInt(i + 1); int t = free[i]; free[i] = free[j]; free[j] = t; }
            var rest = new List<int>();
            foreach (var n in nodes) if (!A.ContainsKey(n.Id)) rest.Add(n.Id);
            for (int k = 0; k < rest.Count; k++) A[rest[k]] = free[k];

            System.Func<Dictionary<int, Vector2>> pOf = () =>
            {
                var P = new Dictionary<int, Vector2>();
                foreach (var n in nodes) P[n.Id] = slots[A[n.Id]];
                return P;
            };
            float cur = ScatterEnergy(nodes, pOf(), edges);
            float bestE = cur;
            var bestA = new Dictionary<int, int>(A);
            if (rest.Count > 0)
            {
                for (int k = 0; k < ScatterIterations; k++)
                {
                    double T = 150.0 * (1.0 - k / (double)ScatterIterations) + 0.3;
                    int i = rest[rng.NextInt(rest.Count)];
                    if (rng.NextDouble() < 0.3)
                    {
                        var used = new HashSet<int>(A.Values);
                        var unused = new List<int>();
                        for (int q = 0; q < slots.Length; q++) if (!used.Contains(q)) unused.Add(q);
                        if (unused.Count == 0) continue;
                        int old = A[i];
                        A[i] = unused[rng.NextInt(unused.Count)];
                        float e = ScatterEnergy(nodes, pOf(), edges);
                        if (e <= cur || rng.NextDouble() < System.Math.Exp((cur - e) / T)) cur = e; else A[i] = old;
                    }
                    else
                    {
                        int j = rest[rng.NextInt(rest.Count)];
                        if (i == j) continue;
                        int t = A[i]; A[i] = A[j]; A[j] = t;
                        float e = ScatterEnergy(nodes, pOf(), edges);
                        if (e <= cur || rng.NextDouble() < System.Math.Exp((cur - e) / T)) cur = e; else { t = A[i]; A[i] = A[j]; A[j] = t; }
                    }
                    if (cur < bestE) { bestE = cur; bestA = new Dictionary<int, int>(A); }
                }
            }
            var result = new Dictionary<int, Vector2>();
            foreach (var n in nodes) result[n.Id] = slots[bestA[n.Id]];
            _scatterCacheNodes = nodes;
            _scatterCacheSeed = seed;
            _scatterCache = new Dictionary<int, Vector2>(result);
            return result;
        }

        static Vector2 Bez(Vector2 a, Vector2 b, float t)
        {
            float mx = (a.x + b.x) * 0.5f;
            Vector2 p1 = new Vector2(mx, a.y), p2 = new Vector2(mx, b.y);
            float u = 1f - t;
            return u * u * u * a + 3f * u * u * t * p1 + 3f * u * t * t * p2 + t * t * t * b;
        }

        static void DrawArrowRoute(Transform root, Sprite line, Sprite arrow, Vector2 a, Vector2 b,
            float ra, float rb, bool hot, bool walked)
        {
            // straight line from a to b, as in the web preview (v5)
            const int N = 120;
            var pts = new Vector2[N + 1];
            for (int i = 0; i <= N; i++) pts[i] = Vector2.Lerp(a, b, i / (float)N); // v5: straight routes

            int i0 = 0;
            while (i0 < N && Vector2.Distance(pts[i0], a) < ra + 6f) i0++;
            int i1 = N;
            while (i1 > 0 && Vector2.Distance(pts[i1], b) < rb + 16f) i1--;
            if (i1 <= i0 + 1) return;

            Color c = hot ? RouteHot : walked ? RouteWalked : RouteYellow;
            float w = hot ? 3.6f : 3f;

            for (int i = i0; i < i1; i++)
            {
                Vector2 p = pts[i], q = pts[i + 1];
                Vector2 dv = q - p;
                float len = dv.magnitude;
                if (len < 0.01f) continue;
                float ang = Mathf.Atan2(-dv.y, dv.x) * Mathf.Rad2Deg; // design y is down, canvas y is up
                Vector2 mid = (p + q) * 0.5f;
                var sh = MakeImage(root, "RouteShadow", line, ToCanvas(mid.x, mid.y), new Vector2(len + 1.5f, w + 3f));
                sh.color = RouteShadow;
                sh.raycastTarget = false;
                sh.rectTransform.localEulerAngles = new Vector3(0f, 0f, ang);
                var seg = MakeImage(root, "RouteLine", line, ToCanvas(mid.x, mid.y), new Vector2(len + 1.2f, w));
                seg.color = c;
                seg.raycastTarget = false;
                seg.rectTransform.localEulerAngles = new Vector3(0f, 0f, ang);
            }

            // arrow head: tip just past the trimmed end, pointing along the curve
            Vector2 tip = pts[Mathf.Min(N, i1 + 1)];
            Vector2 back = pts[Mathf.Max(0, i1 - 3)];
            Vector2 dir = tip - back;
            float hang = Mathf.Atan2(-dir.y, dir.x) * Mathf.Rad2Deg;
            const float L = 18f, Wd = 16f;
            // map_arrow.png points right with its tip at the right edge, so shift the centre back by half its length
            Vector2 dn = dir.normalized;
            Vector2 centre = tip - dn * (L * 0.5f);
            var head = MakeImage(root, "RouteArrow", arrow, ToCanvas(centre.x, centre.y), new Vector2(L, Wd));
            head.color = new Color(c.r, c.g, c.b, Mathf.Min(1f, c.a + 0.08f));
            head.raycastTarget = false;
            head.rectTransform.localEulerAngles = new Vector3(0f, 0f, hang);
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

    /// <summary>Keeps the map status banner in sync with player progress.</summary>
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
            _text.text = _progress.HeroNameZh +
                "　HP " + _progress.Hp + "/" + _progress.MaxHp +
                "　金幣 " + _progress.Gold +
                "　骰×" + _progress.DiceCount +
                "　武器：" + (_progress.Weapon != null ? _progress.Weapon.NameZh : "無");
        }
    }
}
