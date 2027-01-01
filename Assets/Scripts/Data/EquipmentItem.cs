using System;
using System.Collections.Generic;
using UnityEngine;

namespace Mumei
{
    public enum EquipTier { Normal, Rare, Named }

    [Serializable]
    public class EquipmentItem
    {
        public string Id;
        public string NameZh;
        public EquipTier Tier;
        public string DescriptionZh;
        public DieFace UpgradeFace = DieFace.Attack;
        public int UpgradeCount = 1;
        public int AttackBonus;
        public int DefenseBonus;
        public bool IsWeapon;
        public bool IsShield;
        public bool IsJob;
        public bool IsHelmet;
        public bool IsArmor;
        public bool IsUnderclothes;
        public bool IsBoots;
        public bool IsConsumable;
        public int HealAmount;
        public bool RestoresLimbs;

        public string TypeId => Id != null && Id.EndsWith("#2") ? Id.Substring(0, Id.Length - 2) : Id;
        public string SkillName => TypeId == "wooden_blade" ? "居合斬" : Id == "round_shield" ? "盾反" :
            Id == "boots" ? "側步" : "";
        public string DiceDescription
        {
            get
            {
                switch (TypeId)
                {
                    case "wooden_blade": return "紫骰 2/6 · 鎖定居合斬：先手重擊，無視 2 格擋。";
                    case "round_shield": return "藍骰 2/6 · 鎖定盾反：格擋 +4，完全格擋時反擊 4 點一次。";
                    case "boots": return "綠骰 2/6 · 鎖定側步：避開本回合首次命中。";
                    default: return (IsWeapon && Id != "fist") || IsJob ?
                        "3/6 · 鎖定" + DiceRoller.FaceNameZh(UpgradeFace) : "";
                }
            }
        }

        public bool TwoHanded => IsWeapon && (Id == "hero_greatsword" || Id == "long_blade" || Id == "meibing_katana");
        public int Width => IsWeapon ? (TwoHanded && Id != "meibing_katana" ? 2 : 1) :
            IsShield || IsArmor || IsUnderclothes ? 2 : 1;
        public int Height => IsWeapon ? (TypeId == "bandit_blade" ? 2 : Id == "hero_greatsword" || Id == "meibing_katana" ? 4 : 3) :
            IsConsumable || IsJob || IsHelmet ? 1 : IsArmor ? 3 : 2;

        public static EquipmentItem Armor(bool helmet) => new EquipmentItem
        {
            Id = helmet ? "helm" : "mail", NameZh = helmet ? "銅脊鐵盔" : "暮鋼札甲",
            IsHelmet = helmet, IsArmor = !helmet, DefenseBonus = helmet ? 1 : 2,
            UpgradeFace = DieFace.Defense, DescriptionZh = helmet ? "格擋 +1" : "格擋 +2"
        };

        public static EquipmentItem PeasantTunic() => new EquipmentItem
        {
            Id = "peasant_tunic", NameZh = "破爛平民衫", Tier = EquipTier.Normal,
            IsUnderclothes = true, DefenseBonus = 0, UpgradeCount = 0,
            DescriptionZh = "粗布補丁衣褲，遮住監犯鐵鐐。"
        };

        public static EquipmentItem PeasantHood() => new EquipmentItem
        {
            Id = "peasant_hood", NameZh = "補丁布帽", Tier = EquipTier.Normal,
            IsHelmet = true, DefenseBonus = 0, UpgradeCount = 0,
            DescriptionZh = "破舊布帽，勉強遮蔽面容。"
        };

        public static EquipmentItem TravelerBoots() => new EquipmentItem
        {
            Id = "boots", NameZh = "逃亡者短靴", Tier = EquipTier.Normal,
            IsBoots = true, DefenseBonus = 1, UpgradeFace = DieFace.Move, UpgradeCount = 1,
            DescriptionZh = "格擋 +1 · 側步"
        };

        public static EquipmentItem BanditBlade() => new EquipmentItem
        {
            Id = "bandit_blade", NameZh = "野盜彎刀", Tier = EquipTier.Normal,
            IsWeapon = true, AttackBonus = 2, UpgradeFace = DieFace.Attack, UpgradeCount = 1,
            DescriptionZh = "攻擊 +2 · 空白面變攻擊"
        };

        public static EquipmentItem HeroHelm() => new EquipmentItem
        {
            Id = "hero_helm", NameZh = "誓劍鐵盔", Tier = EquipTier.Rare,
            IsHelmet = true, DefenseBonus = 2, UpgradeFace = DieFace.Defense, UpgradeCount = 1,
            DescriptionZh = "格擋 +2 · 誓劍勇者所佩"
        };

        public static EquipmentItem HeroArmor() => new EquipmentItem
        {
            Id = "hero_armor", NameZh = "誓劍板甲", Tier = EquipTier.Rare,
            IsArmor = true, DefenseBonus = 3, UpgradeFace = DieFace.Defense, UpgradeCount = 1,
            DescriptionZh = "格擋 +3 · 誓劍勇者所佩"
        };

        public static EquipmentItem HeroGreatsword() => new EquipmentItem
        {
            Id = "hero_greatsword", NameZh = "誓劍大劍", Tier = EquipTier.Rare,
            IsWeapon = true, AttackBonus = 3, UpgradeFace = DieFace.HeavyStrike, UpgradeCount = 1,
            DescriptionZh = "攻擊 +3 · 空白面變重擊"
        };

        public static EquipmentItem Bandage() => new EquipmentItem
        {
            Id = "bandage", NameZh = "繃帶", Tier = EquipTier.Normal,
            IsConsumable = true, HealAmount = 8, UpgradeCount = 0,
            DescriptionZh = "消耗品：點擊使用，回復 8 HP"
        };

        public static EquipmentItem HealingPotion() => new EquipmentItem
        {
            Id = "potion", NameZh = "治癒藥水", Tier = EquipTier.Normal,
            IsConsumable = true, HealAmount = 14, UpgradeCount = 0,
            DescriptionZh = "消耗品：點擊使用，回復 14 HP"
        };

        public static EquipmentItem RegenPotion() => new EquipmentItem
        {
            Id = "regen_potion", NameZh = "再生藥", Tier = EquipTier.Rare,
            IsConsumable = true, HealAmount = 6, RestoresLimbs = true, UpgradeCount = 0,
            DescriptionZh = "消耗品：點擊使用，斷肢再生並回復 6 HP"
        };

        public static EquipmentItem Trade(bool medic) => new EquipmentItem
        {
            Id = medic ? "medic" : "warden", IsJob = true,
            NameZh = medic ? "藥師布囊" : "守衛銅印",
            UpgradeFace = medic ? DieFace.Heal : DieFace.Defense,
            DescriptionZh = medic ? "藥師：回復骰" : "守衛：防禦骰"
        };

        public static EquipmentItem Fist()
        {
            return new EquipmentItem
            {
                Id = "fist",
                NameZh = "赤手空拳",
                Tier = EquipTier.Normal,
                DescriptionZh = "雙手無武，改以空手拳擊應戰。",
                UpgradeFace = DieFace.Blank,
                UpgradeCount = 0,
                AttackBonus = 0,
                IsWeapon = true
            };
        }

        public static EquipmentItem WoodenBlade()
        {
            return new EquipmentItem
            {
                Id = "wooden_blade",
                NameZh = "練習木刀",
                Tier = EquipTier.Normal,
                DescriptionZh = "無護手直身練習木刀。攻擊 +1 · 居合斬",
                UpgradeFace = DieFace.HeavyStrike,
                UpgradeCount = 1,
                AttackBonus = 1,
                IsWeapon = true
            };
        }

        public static EquipmentItem LongBlade()
        {
            return new EquipmentItem
            {
                Id = "long_blade",
                NameZh = "長刃",
                Tier = EquipTier.Rare,
                DescriptionZh = "空白面變為重擊。",
                UpgradeFace = DieFace.HeavyStrike,
                UpgradeCount = 1,
                AttackBonus = 2,
                IsWeapon = true
            };
        }

        public static EquipmentItem RoundShield()
        {
            return new EquipmentItem
            {
                Id = "round_shield",
                NameZh = "獄卒圓盾",
                Tier = EquipTier.Normal,
                DescriptionZh = "格擋 +1 · 盾反",
                UpgradeFace = DieFace.Defense,
                UpgradeCount = 1,
                DefenseBonus = 1,
                IsShield = true
            };
        }

        public static EquipmentItem Starter(string origin)
        {
            bool eu = origin == "european", cn = origin == "chinese";
            return new EquipmentItem
            {
                Id = "starter_" + origin,
                NameZh = eu ? "木棍" : cn ? "木杖" : "木刀",
                Tier = EquipTier.Normal,
                DescriptionZh = eu ? "防禦起手武器。" : cn ? "靈巧起手武器 · 閃避面。" : "直身無護手練習木刀。",
                UpgradeFace = eu ? DieFace.Defense : cn ? DieFace.Move : DieFace.Attack,
                UpgradeCount = 1,
                AttackBonus = 1,
                IsWeapon = true
            };
        }

        public static EquipmentItem MeibingKatana()
        {
            return new EquipmentItem
            {
                Id = "meibing_katana",
                NameZh = "銘兵・無名刀",
                Tier = EquipTier.Named,
                DescriptionZh = "刻有古銘的名刃。兩面空白變重擊。",
                UpgradeFace = DieFace.HeavyStrike,
                UpgradeCount = 2,
                AttackBonus = 4,
                IsWeapon = true
            };
        }
    }

    public static class EquipmentCatalog
    {
        public static EquipmentItem RandomLoot(bool rare)
        {
            if (rare && UnityEngine.Random.value < 0.35f)
                return EquipmentItem.MeibingKatana();
            int r = UnityEngine.Random.Range(0, 7);
            if (r == 0) return EquipmentItem.WoodenBlade();
            if (r == 1) return EquipmentItem.LongBlade();
            if (r == 2) return EquipmentItem.RoundShield();
            if (r == 3) return EquipmentItem.Armor(true);
            if (r == 4) return EquipmentItem.Armor(false);
            if (r == 5) return EquipmentItem.TravelerBoots();
            return EquipmentItem.Trade(UnityEngine.Random.value < .5f);
        }

        /// <summary>Map chest pool: combined wearable gear + consumables/utility + class seals.</summary>
        public static EquipmentItem RandomChestLoot(bool late)
        {
            float roll = UnityEngine.Random.value;
            if (roll < 0.40f)
            {
                // Consumables & utility
                float c = UnityEngine.Random.value;
                if (c < 0.45f) return EquipmentItem.Bandage();
                if (c < 0.80f) return EquipmentItem.HealingPotion();
                return EquipmentItem.RegenPotion();
            }
            if (roll < 0.52f)
            {
                return EquipmentItem.Trade(UnityEngine.Random.value < 0.5f);
            }
            // Wearable gear
            int g = UnityEngine.Random.Range(0, late ? 9 : 7);
            switch (g)
            {
                case 0: return EquipmentItem.PeasantTunic();
                case 1: return EquipmentItem.PeasantHood();
                case 2: return EquipmentItem.WoodenBlade();
                case 3: return EquipmentItem.RoundShield();
                case 4: return EquipmentItem.TravelerBoots();
                case 5: return EquipmentItem.BanditBlade();
                case 6: return EquipmentItem.Armor(true);
                case 7: return EquipmentItem.Armor(false);
                default: return EquipmentItem.LongBlade();
            }
        }
    }
}
