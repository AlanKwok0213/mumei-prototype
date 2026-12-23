using System.Collections.Generic;
using UnityEngine;

namespace Mumei
{
    public class PlayerProgress
    {
        public string HeroNameZh = "無銘武士";
        public int MaxHp = 30;
        public int Hp = 30;
        public int Level = 1;
        public int Xp = 0;
        public int Gold = 0;
        public int DiceCount = 3;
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

            ApplyUpgrade(faces, Weapon);
            ApplyUpgrade(faces, Shield);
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

        public void GainXp(int amount)
        {
            Xp += amount;
            while (Xp >= Level * 10)
            {
                Xp -= Level * 10;
                Level++;
                MaxHp += 5;
                Hp = MaxHp;
                if (Level == 3 || Level == 5)
                    DiceCount = Mathf.Min(5, DiceCount + 1);
            }
        }

        public void Equip(EquipmentItem item)
        {
            if (item == null) return;
            if (item.IsWeapon) Weapon = item;
            else if (item.IsShield) Shield = item;
            if (!Inventory.Exists(i => i.Id == item.Id))
                Inventory.Add(item);
        }
    }
}
