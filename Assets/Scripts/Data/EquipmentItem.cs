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
        public int Width => IsWeapon ? 3 : IsHelmet ? 1 : 2;
        public int Height => IsWeapon || IsHelmet ? 1 : 2;

        public static EquipmentItem Armor(bool helmet) => new EquipmentItem
        {
            Id = helmet ? "helm" : "mail", NameZh = helmet ? "銅脊鐵盔" : "暮鋼札甲",
            IsHelmet = helmet, IsArmor = !helmet, DefenseBonus = helmet ? 1 : 2,
            UpgradeFace = DieFace.Defense, DescriptionZh = helmet ? "格擋 +1" : "格擋 +2"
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
                DescriptionZh = "未持銘兵，只能用拳頭。",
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
                NameZh = "木刀",
                Tier = EquipTier.Normal,
                DescriptionZh = "路邊拾到的練習刀。空白面變為攻擊。",
                UpgradeFace = DieFace.Attack,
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
                NameZh = "圓盾",
                Tier = EquipTier.Normal,
                DescriptionZh = "多一面防禦。",
                UpgradeFace = DieFace.Defense,
                UpgradeCount = 1,
                DefenseBonus = 1,
                IsShield = true
            };
        }

        public static EquipmentItem MeiBingKatana()
        {
            return new EquipmentItem
            {
                Id = "meibing_katana",
                NameZh = "銘兵・曉斬",
                Tier = EquipTier.Named,
                DescriptionZh = "失散的銘兵之一。兩面空白變重擊。",
                UpgradeFace = DieFace.HeavyStrike,
                UpgradeCount = 2,
                AttackBonus = 4,
                IsWeapon = true
            };
        }
    }

    public static class EquipmentCatalog
    {
        public static List<EquipmentItem> AllLoot = new List<EquipmentItem>
        {
            EquipmentItem.WoodenBlade(),
            EquipmentItem.LongBlade(),
            EquipmentItem.RoundShield(),
            EquipmentItem.Armor(true),
            EquipmentItem.Armor(false),
            EquipmentItem.MeiBingKatana()
        };

        public static EquipmentItem RandomLoot(bool allowNamed = false)
        {
            var pool = AllLoot.FindAll(e => allowNamed || e.Tier != EquipTier.Named);
            return pool[UnityEngine.Random.Range(0, pool.Count)];
        }
    }
}
