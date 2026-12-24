using System.Collections.Generic;
using UnityEngine;

namespace Mumei
{
    public class DiceRoller
    {
        public List<DieFace> Faces = new List<DieFace>();
        public List<DieFace> CurrentRoll = new List<DieFace>();
        public bool RerollUsed;
        public readonly HashSet<int> Locked = new HashSet<int>();

        public void SetFaces(List<DieFace> faces)
        {
            Faces = new List<DieFace>(faces);
        }

        public List<DieFace> Roll(int count)
        {
            CurrentRoll = new List<DieFace>();
            for (int i = 0; i < count; i++)
                CurrentRoll.Add(Faces[Random.Range(0, Faces.Count)]);
            RerollUsed = false;
            Locked.Clear();
            return CurrentRoll;
        }

        public bool TryReroll()
        {
            if (RerollUsed || Locked.Count == CurrentRoll.Count) return false;
            for (int i = 0; i < CurrentRoll.Count; i++)
                if (!Locked.Contains(i))
                    CurrentRoll[i] = Faces[Random.Range(0, Faces.Count)];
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
