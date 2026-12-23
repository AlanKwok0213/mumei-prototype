using System;
using System.Collections.Generic;

namespace Mumei
{
    public class ExploreEventDef
    {
        public string TitleZh;
        public string BodyZh;
        public DieFace Required;
        public string SuccessZh;
        public string FailZh;
        public bool FailStartsCombat;
        public bool SuccessGivesLoot;
        public int FailDamage = 4;
    }

    public static class ExploreEventCatalog
    {
        public static List<ExploreEventDef> All = new List<ExploreEventDef>
        {
            new ExploreEventDef
            {
                TitleZh = "斷橋",
                BodyZh = "山路斷橋搖搖欲墜。需要「防禦」稳住身體過橋。",
                Required = DieFace.Defense,
                SuccessZh = "你稳住身形，安全過橋，發現對岸有人留下的小袋金幣。",
                FailZh = "橋板斷裂，你摔傷了。",
                FailDamage = 5,
                SuccessGivesLoot = false
            },
            new ExploreEventDef
            {
                TitleZh = "鎖上的古墳",
                BodyZh = "石門需要用力撬開。擲出「攻擊」或「重擊」才能打開。",
                Required = DieFace.Attack,
                SuccessZh = "石門開啟，裡面有一件舊兵器。",
                FailZh = "機關觸發，墓中影子撲出！",
                FailStartsCombat = true,
                SuccessGivesLoot = true
            },
            new ExploreEventDef
            {
                TitleZh = "受傷旅人",
                BodyZh = "路邊有人受傷。用「回復」為他包紮，他會報恩。",
                Required = DieFace.Heal,
                SuccessZh = "旅人康復，送你一面圓盾。",
                FailZh = "傷口惡化，他也搶走你一點物資逃走了。你受了傷。",
                FailDamage = 3,
                SuccessGivesLoot = true
            },
            new ExploreEventDef
            {
                TitleZh = "霧中岔路",
                BodyZh = "濃霧裡方向盡失。需要「轉身」辨明來時路。",
                Required = DieFace.Turn,
                SuccessZh = "你找回方位，還抄近路找到寶箱殘跡。",
                FailZh = "在霧裡兜圈，被毒蟲咬傷。",
                FailDamage = 4
            },
            new ExploreEventDef
            {
                TitleZh = "崩塌的棧道",
                BodyZh = "必須快速「移動」搶過即將掉落的木板。",
                Required = DieFace.Move,
                SuccessZh = "你躍過斷口，拾到散落的金幣。",
                FailZh = "木板掉落，你勉強抓住邊緣，手臂受傷。",
                FailDamage = 4
            }
        };

        public static ExploreEventDef RandomEvent()
        {
            return All[UnityEngine.Random.Range(0, All.Count)];
        }

        // Attack requirement also accepts HeavyStrike
        public static bool Matches(DieFace rolled, DieFace required)
        {
            if (rolled == required) return true;
            if (required == DieFace.Attack && rolled == DieFace.HeavyStrike) return true;
            return false;
        }
    }
}
