using UnityEngine;

namespace Mumei
{
    public enum BodyPart { Head, Torso, RightArm, LeftArm, LeftLeg, RightLeg }

    public class FighterActor
    {
        public const int PartCount = 6;
        public int[] Wounds = new int[PartCount];
        public int MissingLimbs;
        public bool Disarmed;
        public bool Missing(BodyPart part) => (MissingLimbs & (1 << (int)part)) != 0;
        public bool HasIntactArm => !Missing(BodyPart.RightArm) || !Missing(BodyPart.LeftArm);
        public bool CanAttack => HasIntactArm;

        // Shared humanoid equipment slots (used by both protagonist & every enemy/NPC!)
        public EquipmentItem EquipHelmet;
        public EquipmentItem EquipArmor;
        public EquipmentItem EquipUnderclothes;
        public EquipmentItem EquipWeapon;
        public EquipmentItem EquipShield;
        public EquipmentItem EquipBoots;
        public string RigPreset = "bandit";

        public bool HasActiveWeapon => EquipWeapon != null && EquipWeapon.IsWeapon && EquipWeapon.Id != "fist" &&
                                       !Disarmed && !Missing(BodyPart.RightArm);
        public bool HasActiveShield => EquipShield != null && EquipShield.IsShield && !Missing(BodyPart.LeftArm);
        public int EquipDefenseBonus => (EquipHelmet?.DefenseBonus ?? 0) + (EquipArmor?.DefenseBonus ?? 0) +
                                        (EquipUnderclothes?.DefenseBonus ?? 0) + (EquipBoots?.DefenseBonus ?? 0);
        public int EquipAttackBonus => HasActiveWeapon ? EquipWeapon.AttackBonus : 0;

        public EquipmentItem GearOnPart(BodyPart part)
        {
            switch (part)
            {
                case BodyPart.Head: return EquipHelmet;
                case BodyPart.Torso: return EquipArmor ?? EquipUnderclothes;
                case BodyPart.RightArm: return HasActiveWeapon ? EquipWeapon : null;
                case BodyPart.LeftArm: return HasActiveShield ? EquipShield : null;
                case BodyPart.RightLeg:
                case BodyPart.LeftLeg: return EquipBoots;
                default: return null;
            }
        }

        public static int Accuracy(BodyPart part)
        {
            switch (part)
            {
                case BodyPart.Head: return 45;
                case BodyPart.Torso: return 95;
                case BodyPart.RightLeg:
                case BodyPart.LeftLeg: return 80;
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
        public int FocusBonus;
        public Sprite IdleSprite;
        public Sprite AttackSprite;
        public GameObject View;
        public SpriteRenderer Renderer;
        public bool IsAlive => Hp > 0;

        public void ResetBlock() { Block = 0; }
        public void GainBlock(int amount) { Block += amount; }

        public int ApplyDamage(int raw, int ignoreBlock = 0)
        {
            int absorbed = Mathf.Min(Mathf.Max(0, Block - ignoreBlock), raw);
            Block -= absorbed;
            int hpLoss = raw - absorbed;
            Hp = Mathf.Max(0, Hp - hpLoss);
            return hpLoss;
        }
    }
}
