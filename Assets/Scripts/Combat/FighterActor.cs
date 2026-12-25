using UnityEngine;

namespace Mumei
{
    public enum BodyPart { Head, Torso, RightArm, LeftArm, Legs }

    public class FighterActor
    {
        public readonly int[] Wounds = new int[5];
        public int MissingLimbs;
        public bool Disarmed;
        public bool Missing(BodyPart part) => (MissingLimbs & (1 << (int)part)) != 0;
        public static int Accuracy(BodyPart part)
        {
            switch (part)
            {
                case BodyPart.Head: return 45;
                case BodyPart.Torso: return 95;
                case BodyPart.Legs: return 80;
                default: return 70;
            }
        }
        public string NameZh;
        public bool IsPlayer;
        public int MaxHp;
        public int Hp;
        public int Position; // 0..4 on the lane
        public Facing Facing = Facing.Right;
        public int AttackPower = 4;
        public int DefensePower = 2;
        public int Block;
        public Sprite IdleSprite;
        public Sprite AttackSprite;
        public GameObject View;
        public SpriteRenderer Renderer;
        public bool IsAlive => Hp > 0;

        public void ResetBlock() { Block = 0; }

        public void GainBlock(int amount) { Block += amount; }

        public int ApplyDamage(int raw)
        {
            int absorbed = Mathf.Min(Block, raw);
            Block -= absorbed;
            int hpLoss = raw - absorbed;
            Hp = Mathf.Max(0, Hp - hpLoss);
            return hpLoss;
        }
    }
}
