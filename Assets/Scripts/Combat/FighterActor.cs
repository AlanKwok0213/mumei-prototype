using UnityEngine;

namespace Mumei
{
    public class FighterActor
    {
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
