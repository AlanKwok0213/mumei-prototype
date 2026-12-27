using UnityEngine;

namespace Mumei
{
    public static class ActionResolver
    {
        public static int ComputeAttackDamage(FighterActor attacker, FighterActor defender, bool heavy, int weaponBonus)
        {
            int focus = attacker != null ? attacker.FocusBonus : 0;
            int baseDmg = attacker.AttackPower + weaponBonus + focus + (heavy ? 4 : 0);
            return Mathf.Max(1, baseDmg);
        }
    }
}
