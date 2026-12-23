using UnityEngine;

namespace Mumei
{
    public static class ActionResolver
    {
        public const int LaneSize = 5;

        public static float DirectionMultiplier(FighterActor attacker, FighterActor defender)
        {
            // Same cell or adjacent: check facing relative to defender
            int delta = defender.Position - attacker.Position;
            if (delta == 0)
            {
                // overlapping / melee hug — treat as front
                return 1f;
            }

            bool approachingFromRight = delta < 0; // attacker is to the right of defender
            bool defenderFacesRight = defender.Facing == Facing.Right;

            // Back: attacker is behind where defender is looking
            bool fromBack = defenderFacesRight ? approachingFromRight : !approachingFromRight;
            // Side: attacker not in the column the defender faces toward, but not fully back —
            // simplified: if attacker faces same way as defender while adjacent => side/back lean
            bool sameFacing = attacker.Facing == defender.Facing;

            if (fromBack) return 1.75f;
            if (sameFacing) return 1.35f; // side-ish
            return 1f; // front
        }

        public static string DirectionLabelZh(FighterActor attacker, FighterActor defender)
        {
            float m = DirectionMultiplier(attacker, defender);
            if (m >= 1.7f) return "背擊";
            if (m >= 1.3f) return "側擊";
            return "正擊";
        }

        public static int ComputeAttackDamage(FighterActor attacker, FighterActor defender, bool heavy, int weaponBonus)
        {
            int baseDmg = attacker.AttackPower + weaponBonus + (heavy ? 4 : 0);
            float mult = DirectionMultiplier(attacker, defender);
            return Mathf.Max(1, Mathf.RoundToInt(baseDmg * mult));
        }
    }
}
