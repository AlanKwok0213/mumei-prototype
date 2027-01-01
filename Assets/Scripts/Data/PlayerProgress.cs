using System.Collections.Generic;
using UnityEngine;

namespace Mumei
{
    [System.Serializable]
    public partial class PlayerProgress
    {
        public string Portrait = "prisoner_base";
        public bool AshHood;
        public int Birth, Youth, Motive;
        public int Hood, Hair, Beard, Scar, Mask, Skin = 1, Cloth;
        public int BodyBuild;
        public bool ShadowMask = false;
        public int FistBonus;
        public string TraitZh = "無銘逃犯";
        public int FlagShape, FlagColor, Emblem, EmblemColor = 1;
        public string Banner = "斷鐐";
        public const string DefaultName = "無銘";
        public string HeroNameZh = DefaultName;
        public int MaxHp = 30;
        public int Hp = 30;
        public int Gold = 0;
        public int Turns;
        public int Credit = 45;
        public EquipmentItem Job;
        public EquipmentItem Helmet, Armor, Underclothes, Boots;
        public int ArmorBlock => (Helmet?.DefenseBonus ?? 0) + (Armor?.DefenseBonus ?? 0) +
                                 (Underclothes?.DefenseBonus ?? 0) + (Boots?.DefenseBonus ?? 0);
        public int MissingLimbs;
        [SerializeField] int[] bodyWounds;
        public int[] BodyWounds
        {
            get
            {
                if (bodyWounds == null || bodyWounds.Length != FighterActor.PartCount)
                    System.Array.Resize(ref bodyWounds, FighterActor.PartCount);
                return bodyWounds;
            }
        }
        public bool BothArmsMissing =>
            (MissingLimbs & (1 << (int)BodyPart.RightArm)) != 0 &&
            (MissingLimbs & (1 << (int)BodyPart.LeftArm)) != 0;
        public bool CanUseFist => !BothArmsMissing;
        public bool HasWeapon => (Weapon?.TwoHanded != true || (MissingLimbs & (1 << (int)BodyPart.LeftArm)) == 0) && (MissingLimbs & (1 << (int)BodyPart.RightArm)) == 0 && Weapon?.IsWeapon == true && Weapon.Id != "fist";
        public EquipmentItem SecondWeapon;
        public int WeaponCapacity => Weapon?.TwoHanded == true || Shield?.IsShield == true ? 1 : 2;
        public bool HasSecondWeapon => HasWeapon && WeaponCapacity == 2 && SecondWeapon?.IsWeapon == true &&
            (MissingLimbs & (1 << (int)BodyPart.LeftArm)) == 0;
        public bool IsUnarmed => !HasWeapon && !HasSecondWeapon;
        public int WeaponBonus => (HasWeapon ? Weapon.AttackBonus : 0) + (HasSecondWeapon ? SecondWeapon.AttackBonus : 0);
        public bool HasShield => !HasSecondWeapon && (MissingLimbs & (1 << (int)BodyPart.LeftArm)) == 0 && Shield != null && Shield.IsShield;
        public bool HasJob => Job != null && !string.IsNullOrEmpty(Job.Id);
        public bool HasShieldDie => HasShield && Shield.Id == "round_shield";
        public bool HasBootsDie => Boots?.Id == "boots" && Boots.IsBoots;
        public int DiceCount => 3 + (HasWeapon ? 1 : 0) + (HasSecondWeapon ? 1 : 0) +
            (HasShieldDie ? 1 : 0) + (HasBootsDie ? 1 : 0) + (HasJob ? 1 : 0);
        public EquipmentItem Weapon = EquipmentItem.Fist();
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
            if (Boots != null && Boots.IsBoots) ApplyUpgrade(faces, Boots);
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

        public bool UseConsumable(string id)
        {
            var item = Inventory.Find(i => i.Id == id && i.IsConsumable);
            if (item == null) return false;
            if (item.HealAmount > 0) Heal(item.HealAmount);
            if (item.RestoresLimbs)
            {
                MissingLimbs = 0;
                System.Array.Clear(BodyWounds, 0, FighterActor.PartCount);
            }
            Inventory.Remove(item);
            Positions.RemoveAll(p => p.Id == id);
            return true;
        }

        public void AddToPack(EquipmentItem item, bool autoEquipIfEmpty = false)
        {
            if (item == null) return;
            IdentifySecondBlade(item);
            // Allow multiple consumables with unique ids
            if (item.IsConsumable && Inventory.Exists(i => i.Id == item.Id))
            {
                int n = 2;
                string baseId = item.Id;
                while (Inventory.Exists(i => i.Id == baseId + "_" + n)) n++;
                item.Id = baseId + "_" + n;
            }
            if (!Inventory.Exists(i => i.Id == item.Id))
                Inventory.Add(item);

            if (autoEquipIfEmpty && !item.IsConsumable) Equip(item);
            else ArrangeInventory();
        }

        void IdentifySecondBlade(EquipmentItem item)
        {
            if (item.IsWeapon && !item.TwoHanded && item.Id != "fist" && item.Id == item.TypeId &&
                !Inventory.Contains(item) && Inventory.Exists(i => i.Id == item.Id))
                item.Id += "#2";
        }

        public void Equip(EquipmentItem item)
        {
            if (item == null) return;
            if (item.IsConsumable) { AddToPack(item); return; }
            IdentifySecondBlade(item);
            if (!Inventory.Exists(i => i.Id == item.Id)) Inventory.Add(item);
            ArrangeInventory();
            if (AreaFor(item) == Storage.Gear || !CanWear(item)) return;
            if (!TryPlace(item, Storage.Gear)) return;
            Positions.RemoveAll(p => p.Id == item.Id && p.Area == Storage.Pack);
            Wear(item);
        }

        void Wear(EquipmentItem item)
        {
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
            }
            else if (item.IsHelmet) Helmet = item;
            else if (item.IsArmor) Armor = item;
            else if (item.IsUnderclothes) Underclothes = item;
            else if (item.IsBoots) Boots = item;
        }
    }
}
