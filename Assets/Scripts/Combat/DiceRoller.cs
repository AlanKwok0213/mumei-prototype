using System.Collections.Generic;
using UnityEngine;

namespace Mumei
{
    public class DiceRoller
    {
        public List<DieFace> Faces = new List<DieFace>();
        public List<DieFace> CurrentRoll = new List<DieFace>();
        public bool RerollUsed;
        public bool RerollGranted;
        public bool CanReroll => RerollGranted && !RerollUsed && Locked.Count < CurrentRoll.Count;
        public readonly HashSet<int> Locked = new HashSet<int>();
        public DieFace? TradeFace;
        public readonly List<DieFace> WeaponFaces = new List<DieFace>();

        DieFace Sample(int index)
        {
            if (index >= 3 && index < 3 + WeaponFaces.Count)
                return Random.value < .5f ? WeaponFaces[index - 3] : DieFace.Attack;
            if (index == 3 + WeaponFaces.Count && TradeFace.HasValue)
                return Random.value < .75f ? TradeFace.Value : DieFace.Move;
            return Faces[Random.Range(0, Faces.Count)];
        }

        public void SetFaces(List<DieFace> faces)
        {
            Faces = new List<DieFace>(faces);
        }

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
                case DieFace.Move: return "移動";
                case DieFace.Turn: return "轉身";
                case DieFace.Blank: return "空白";
                case DieFace.HeavyStrike: return "重擊";
                default: return face.ToString();
            }
        }
    }
}
