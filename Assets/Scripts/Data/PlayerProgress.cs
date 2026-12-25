using System.Collections.Generic;
using UnityEngine;

namespace Mumei
{
    [System.Serializable]
    public partial class PlayerProgress
    {
        public string Portrait = "ashen_japanese";
        public bool AshHood;
        public int Birth, Youth, Motive;
        public int Hood, Hair, Mask, Skin, Cloth;
        public int FlagShape, FlagColor, Emblem, EmblemColor;
        public string Banner;
        public string HeroNameZh = "無銘武士";
        public int MaxHp = 30;
        public int Hp = 30;
        public int Gold = 0;
        public int Turns;
        public int Credit = 60;
        public EquipmentItem Job;
        public EquipmentItem Helmet, Armor;
        public int ArmorBlock => (Helmet?.DefenseBonus ?? 0) + (Armor?.DefenseBonus ?? 0);
        public int MissingLimbs;
        public bool HasWeapon => (MissingLimbs & (1 << (int)BodyPart.RightArm)) == 0 && Weapon?.IsWeapon == true && Weapon.Id != "fist";
        public EquipmentItem SecondWeapon;
        public int WeaponCapacity => Job?.Id == "warden" ? 2 : 1;
        public bool HasSecondWeapon => HasWeapon && WeaponCapacity == 2 && SecondWeapon?.IsWeapon == true &&
            (MissingLimbs & (1 << (int)BodyPart.LeftArm)) == 0;
        public int WeaponBonus => (HasWeapon ? Weapon.AttackBonus : 0) + (HasSecondWeapon ? SecondWeapon.AttackBonus : 0);
        public bool HasShield => !HasSecondWeapon && (MissingLimbs & (1 << (int)BodyPart.LeftArm)) == 0 && Shield != null && Shield.IsShield;
        public bool HasJob => Job != null && !string.IsNullOrEmpty(Job.Id);
        public int DiceCount => 3 + (HasWeapon ? 1 : 0) + (HasSecondWeapon ? 1 : 0) + (HasJob ? 1 : 0);
        public EquipmentItem Weapon = EquipmentItem.WoodenBlade();
        public EquipmentItem Shield;
        public List<EquipmentItem> Inventory = new List<EquipmentItem>();
        public int CurrentAct = 1;
        public int NodesCleared;

        public List<DieFace> BuildDieFaces()
        {
            var faces = new List<DieFace>
            {
                DieFace.Attack, DieFace.Defense, DieFace.Heal,
                DieFace.Move, DieFace.Turn, DieFace.Blank
            };

            if (HasWeapon) ApplyUpgrade(faces, Weapon);
            if (HasShield) ApplyUpgrade(faces, Shield);
            return faces;
        }

        static void ApplyUpgrade(List<DieFace> faces, EquipmentItem eq)
        {
            if (eq == null || eq.UpgradeCount <= 0) return;
            int replaced = 0;
            for (int i = 0; i < faces.Count && replaced < eq.UpgradeCount; i++)
            {
                if (faces[i] == DieFace.Blank)
                {
                    faces[i] = eq.UpgradeFace;
                    replaced++;
                }
            }
        }

        public void Heal(int amount) { Hp = Mathf.Min(MaxHp, Hp + amount); }
        public void TakeDamage(int amount) { Hp = Mathf.Max(0, Hp - amount); }

        public void Equip(EquipmentItem item)
        {
            if (item == null) return;
            if (!Inventory.Exists(i => i.Id == item.Id))
                Inventory.Add(item);
            if (item.IsWeapon)
            {
                if (item.Id == Weapon?.Id || item.Id == SecondWeapon?.Id) return;
                if (WeaponCapacity == 2 && Weapon?.IsWeapon == true && Weapon.Id != "fist" && SecondWeapon?.IsWeapon != true && Shield?.IsShield != true)
                    SecondWeapon = item;
                else Weapon = item;
            }
            else if (item.IsShield)
            {
                SecondWeapon = null;
                Shield = item;
            }
            else if (item.IsJob)
            {
                Job = item;
                if (WeaponCapacity == 1) SecondWeapon = null;
            }
            else if (item.IsHelmet) Helmet = item;
            else if (item.IsArmor) Armor = item;
        }
    }
}
