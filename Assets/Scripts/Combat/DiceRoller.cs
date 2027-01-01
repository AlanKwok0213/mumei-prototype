using System.Collections.Generic;
using UnityEngine;

namespace Mumei
{
    public class DiceRoller
    {
        public List<DieFace> CurrentRoll = new List<DieFace>();
        public bool RerollUsed;
        public bool CanReroll => !RerollUsed && Locked.Count < CurrentRoll.Count;
        public readonly HashSet<int> Locked = new HashSet<int>();
        public DieFace? TradeFace;
        public readonly List<DieFace> WeaponFaces = new List<DieFace>();
        readonly List<EquipmentItem> sources = new List<EquipmentItem>();
        public EquipmentItem Source(int index) => index >= 3 && index - 3 < sources.Count ? sources[index - 3] : null;

        public void Configure(PlayerProgress progress)
        {
            sources.Clear();
            WeaponFaces.Clear();
            if (progress.HasWeapon) sources.Add(progress.Weapon);
            if (progress.HasSecondWeapon) sources.Add(progress.SecondWeapon);
            foreach (var weapon in sources)
                WeaponFaces.Add(weapon.TypeId == "wooden_blade" ? DieFace.HeavyStrike : weapon.UpgradeFace);
            if (progress.HasShieldDie) sources.Add(progress.Shield);
            if (progress.HasBootsDie) sources.Add(progress.Boots);
            TradeFace = progress.HasJob ? progress.Job.UpgradeFace : (DieFace?)null;
            if (progress.HasJob) sources.Add(progress.Job);
        }

        public DieFace Side(int index, int side)
        {
            if (index < 3) return side % 2 == 0 ? DieFace.Attack : DieFace.Defense;
            var item = Source(index);
            if (item != null && item.SkillName != "")
                return side >= 2 ? DieFace.Blank : item.TypeId == "wooden_blade" ? DieFace.HeavyStrike : item.UpgradeFace;
            if (item != null && item.IsJob) return side < 3 ? item.UpgradeFace : DieFace.Blank;
            if (index >= 3 && index < 3 + WeaponFaces.Count)
                return side < 3 ? WeaponFaces[index - 3] : DieFace.Blank;
            if (index == 3 + WeaponFaces.Count && TradeFace.HasValue)
                return side < 3 ? TradeFace.Value : DieFace.Blank;
            throw new System.ArgumentOutOfRangeException(nameof(index));
        }

        DieFace Sample(int index) => Side(index, Random.Range(0,6));

        public List<DieFace> Roll(int count)
        {
            CurrentRoll = new List<DieFace>();
            for (int i = 0; i < count; i++)
                CurrentRoll.Add(Sample(i));
            RerollUsed = false;
            Locked.Clear();
            return CurrentRoll;
        }

        public bool TryReroll()
        {
            if (!CanReroll) return false;
            for (int i = 0; i < CurrentRoll.Count; i++)
                if (!Locked.Contains(i))
                    CurrentRoll[i] = Sample(i);
            RerollUsed = true;
            return true;
        }

        public static string FaceNameZh(DieFace face)
        {
            switch (face)
            {
                case DieFace.Attack: return "攻擊";
                case DieFace.Defense: return "防禦";
                case DieFace.Heal: return "回復";
                case DieFace.Move: return "閃避";
                case DieFace.Turn: return "蓄勢";
                case DieFace.Blank: return "空白";
                case DieFace.HeavyStrike: return "重擊";
                default: return face.ToString();
            }
        }
    }
}
