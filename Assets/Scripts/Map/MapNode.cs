using System.Collections.Generic;

namespace Mumei
{
    [System.Serializable]
    public class MapNode
    {
        public int Id;
        public int Column;
        public int Row;
        public NodeType Type;
        public List<int> NextIds = new List<int>();
        public bool Cleared;
        public bool Reachable;
        public bool Available;
        public string TitleZh;
        public string DescZh;
    }

    [System.Serializable]
    public class MapGenerator
    {
        public List<MapNode> Nodes = new List<MapNode>();
        public int StartId;
        public int BossId;
        public bool Island;
        public int Day;
        public int Hero;
        public int Revive;
        public int Hunter = -1;
        public string News;

        public void GenerateIsland()
        {
            Island = true;
            Nodes.Clear();
            for (int y = 0; y < 5; y++)
            for (int x = 0; x < 5; x++)
            {
                if ((x == 0 || x == 4) && (y == 0 || y == 4) && RandomRange(0, 2) == 0) continue;
                var type = PickType(1, 6);
                var node = new MapNode { Id = Nodes.Count, Column = x, Row = y, Type = type };
                if (x == 2 && y == 2) StartId = node.Id;
                if (x == 2 && y == 0) Hero = node.Id;
                foreach (var other in Nodes)
                    if (System.Math.Abs(other.Column - x) + System.Math.Abs(other.Row - y) == 1)
                    {
                        node.NextIds.Add(other.Id);
                        other.NextIds.Add(node.Id);
                    }
                Nodes.Add(node);
            }
            Nodes[StartId].Cleared = true;
            var sites = Nodes.FindAll(n => n.Id != StartId);
            Shuffle(sites);
            var required = new[] { NodeType.Rest, NodeType.Shop, NodeType.Chest, NodeType.Event, NodeType.Elite, NodeType.Battle };
            for (int i = 0; i < required.Length; i++) sites[i].Type = required[i];
            foreach (var n in Nodes) n.TitleZh = TitleFor(n.Type);
        }

        int Distance(int a, int b) => System.Math.Abs(Nodes[a].Column - Nodes[b].Column)
            + System.Math.Abs(Nodes[a].Row - Nodes[b].Row);

        int Approach(int from, int to)
        {
            foreach (int id in Nodes[from].NextIds)
                if (Distance(id, to) < Distance(from, to)) return id;
            return from;
        }

        public void Advance(PlayerProgress player, int destination)
        {
            Day++;
            player.Turns++;
            News = "";
            if (player.Turns % 4 == 0 && player.Credit < 100) player.Credit++;
            if (Day == 8)
            {
                Hunter = StartId;
                foreach (var n in Nodes)
                    if (Distance(n.Id, destination) > Distance(Hunter, destination)) Hunter = n.Id;
                News = player.CurrentAct == 3 ? "魔王降臨" : "世界頭目現身";
            }
            else if (Hunter >= 0 && Day % 2 == 0) Hunter = Approach(Hunter, destination);
            if (Revive > 0)
            {
                if (--Revive == 0) { Hero = StartId; News = "勇者復活"; }
                return;
            }
            if (player.Credit < 30) Hero = Approach(Hero, destination);
            else if (Hunter < 0)
            {
                var exits = Nodes[Hero].NextIds;
                Hero = exits[RandomRange(0, exits.Count)];
            }
            else if (player.CurrentAct < 3 && Hunter != destination)
            {
                Hero = Approach(Hero, Hunter);
                if (Hero != Hunter) return;
                if (RandomRange(0, 100) < 45) { Hunter = -1; News = "勇者擊敗世界頭目"; }
                else { Revive = RandomRange(4, 9); News = "勇者戰死"; }
            }
        }

        public void Generate(int columns = 6)
        {
            Nodes.Clear();
            int id = 0;
            // Start
            var start = new MapNode
            {
                Id = id++,
                Column = 0,
                Row = 1,
                Type = NodeType.Battle,
                TitleZh = "出發・林緣",
                DescZh = "踏入野外。",
                Available = true,
                Reachable = true
            };
            Nodes.Add(start);
            StartId = start.Id;

            var prevCol = new List<MapNode> { start };
            for (int c = 1; c < columns; c++)
            {
                int rows = (c == columns - 1) ? 1 : RandomRange(2, 4);
                var col = new List<MapNode>();
                for (int r = 0; r < rows; r++)
                {
                    var type = PickType(c, columns);
                    var n = new MapNode
                    {
                        Id = id++,
                        Column = c,
                        Row = r,
                        Type = type,
                        TitleZh = TitleFor(type),
                        DescZh = DescFor(type)
                    };
                    Nodes.Add(n);
                    col.Add(n);
                }

                // connect previous column to this
                foreach (var p in prevCol)
                {
                    int links = RandomRange(1, MathfMin(3, col.Count + 1));
                    var shuffled = new List<MapNode>(col);
                    Shuffle(shuffled);
                    for (int i = 0; i < links && i < shuffled.Count; i++)
                        p.NextIds.Add(shuffled[i].Id);
                }
                // ensure every node in col has at least one incoming
                foreach (var n in col)
                {
                    bool hasIn = false;
                    foreach (var p in prevCol)
                        if (p.NextIds.Contains(n.Id)) { hasIn = true; break; }
                    if (!hasIn)
                        prevCol[RandomRange(0, prevCol.Count)].NextIds.Add(n.Id);
                }
                prevCol = col;
            }

            BossId = prevCol[0].Id;
            prevCol[0].Type = NodeType.Boss;
            prevCol[0].TitleZh = "區域頭目・吞兵餘影";
            prevCol[0].DescZh = "吞兵王留下的陰影守衛。";
        }

        static NodeType PickType(int col, int total)
        {
            if (col == total - 1) return NodeType.Boss;
            float roll = UnityEngine.Random.value;
            if (roll < 0.35f) return NodeType.Battle;
            if (roll < 0.48f) return NodeType.Event;
            if (roll < 0.58f) return NodeType.Elite;
            if (roll < 0.68f) return NodeType.Chest;
            if (roll < 0.78f) return NodeType.Rest;
            if (roll < 0.88f) return NodeType.Shop;
            return NodeType.Battle;
        }

        static string TitleFor(NodeType t)
        {
            switch (t)
            {
                case NodeType.Battle: return "遭遇・野盜";
                case NodeType.Elite: return "精銳・鐵面侍";
                case NodeType.Chest: return "寶箱・殘跡";
                case NodeType.Shop: return "流浪商人";
                case NodeType.Rest: return "篝火休憩";
                case NodeType.Event: return "野外探索";
                case NodeType.Boss: return "區域頭目";
                default: return "未知";
            }
        }

        static string DescFor(NodeType t)
        {
            switch (t)
            {
                case NodeType.Battle: return "普通戰鬥。";
                case NodeType.Elite: return "強敵，掉落較好。";
                case NodeType.Chest: return "可能找到裝備。";
                case NodeType.Shop: return "用金幣換裝備。";
                case NodeType.Rest: return "回復生命。";
                case NodeType.Event: return "用行動骰通過事件。";
                case NodeType.Boss: return "擊敗後進入下一區域。";
                default: return "";
            }
        }

        static int RandomRange(int minInclusive, int maxExclusive)
        {
            return UnityEngine.Random.Range(minInclusive, maxExclusive);
        }

        static int MathfMin(int a, int b) { return a < b ? a : b; }

        static void Shuffle<T>(List<T> list)
        {
            for (int i = 0; i < list.Count; i++)
            {
                int j = UnityEngine.Random.Range(i, list.Count);
                var tmp = list[i];
                list[i] = list[j];
                list[j] = tmp;
            }
        }
    }
}
