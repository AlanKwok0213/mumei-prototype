using System;
using System.Collections.Generic;
using System.Text;
using UnityEngine;

namespace Mumei
{
    public class CombatController
    {
        public FighterActor Player;
        public FighterActor Enemy;
        public DiceRoller Dice = new DiceRoller();
        public CombatPhase Phase = CombatPhase.PlayerRoll;
        public List<DieFace> PendingActions = new List<DieFace>();
        public int SelectedDieIndex = -1;
        public string LogZh = "";
        public PlayerProgress Progress;
        public bool IsElite;
        public bool IsBoss;
        public Action OnCombatEnded;
        public Func<string, Sprite> LoadSprite;

        public void StartCombat(PlayerProgress progress, bool elite, bool boss, Func<string, Sprite> loadSprite)
        {
            Progress = progress;
            IsElite = elite;
            IsBoss = boss;
            LoadSprite = loadSprite;
            LogZh = "";

            Player = new FighterActor
            {
                NameZh = progress.HeroNameZh,
                IsPlayer = true,
                MaxHp = progress.Hp > 0 ? progress.MaxHp : 30,
                Hp = progress.Hp,
                Position = 1,
                Facing = Facing.Right,
                AttackPower = 4 + (progress.Weapon != null ? progress.Weapon.AttackBonus : 0),
                DefensePower = 2 + (progress.Shield != null ? progress.Shield.DefenseBonus : 0),
                IdleSprite = loadSprite("samurai_idle"),
                AttackSprite = loadSprite("samurai_attack")
            };

            int eHp = boss ? 40 : elite ? 24 : 14;
            int eAtk = boss ? 7 : elite ? 5 : 3;
            Enemy = new FighterActor
            {
                NameZh = boss ? "吞兵餘影" : elite ? "鐵面侍" : "野盜",
                IsPlayer = false,
                MaxHp = eHp,
                Hp = eHp,
                Position = 3,
                Facing = Facing.Left,
                AttackPower = eAtk,
                DefensePower = elite || boss ? 3 : 1,
                IdleSprite = loadSprite(elite || boss ? "enemy_elite" : "enemy_bandit"),
                AttackSprite = loadSprite(elite || boss ? "enemy_elite" : "enemy_bandit")
            };

            Dice.SetFaces(progress.BuildDieFaces());
            Phase = CombatPhase.PlayerRoll;
            PendingActions.Clear();
            AppendLog(boss ? "頭目戰開始！" : elite ? "精銳出現！" : "戰鬥開始！赤手空拳，小心面向。");
        }

        public void BeginPlayerRoll()
        {
            Phase = CombatPhase.PlayerRoll;
            Player.ResetBlock();
            var roll = Dice.Roll(Progress.DiceCount);
            PendingActions = new List<DieFace>(roll);
            Phase = CombatPhase.PlayerAssign;
            AppendLog("擲骰：" + DescribeRoll(roll) + "（可重擲一次）");
        }

        public bool TryReroll()
        {
            if (Phase != CombatPhase.PlayerAssign || Dice.RerollUsed) return false;
            var roll = Dice.RerollAll(Progress.DiceCount);
            PendingActions = new List<DieFace>(roll);
            AppendLog("重擲：" + DescribeRoll(roll));
            return true;
        }

        public void ResolvePlayerActionsInOrder()
        {
            if (Phase != CombatPhase.PlayerAssign) return;
            Phase = CombatPhase.PlayerResolve;
            foreach (var face in PendingActions)
                ResolveFace(Player, Enemy, face, true);
            PendingActions.Clear();

            if (!Enemy.IsAlive)
            {
                EndVictory();
                return;
            }
            EnemyTurn();
        }

        void EnemyTurn()
        {
            Phase = CombatPhase.EnemyTurn;
            Enemy.ResetBlock();
            // Simple AI: prefer turn/move to get advantage, then attack
            float roll = UnityEngine.Random.value;
            if (Mathf.Abs(Enemy.Position - Player.Position) > 1 && roll < 0.45f)
            {
                ResolveFace(Enemy, Player, DieFace.Move, false);
            }
            else if (ActionResolver.DirectionMultiplier(Enemy, Player) < 1.3f && roll < 0.7f)
            {
                ResolveFace(Enemy, Player, DieFace.Turn, false);
            }
            else if (UnityEngine.Random.value < 0.25f)
            {
                ResolveFace(Enemy, Player, DieFace.Defense, false);
            }
            else
            {
                ResolveFace(Enemy, Player, DieFace.Attack, false);
            }

            if (!Player.IsAlive)
            {
                Progress.Hp = 0;
                AppendLog("你倒下了……");
                Phase = CombatPhase.CheckEnd;
                OnCombatEnded?.Invoke();
                return;
            }

            Phase = CombatPhase.PlayerRoll;
            BeginPlayerRoll();
        }

        void ResolveFace(FighterActor self, FighterActor other, DieFace face, bool isPlayer)
        {
            int weaponBonus = isPlayer && Progress.Weapon != null ? Progress.Weapon.AttackBonus : 0;
            switch (face)
            {
                case DieFace.Attack:
                case DieFace.HeavyStrike:
                {
                    bool heavy = face == DieFace.HeavyStrike;
                    // Must be adjacent or same to attack
                    if (Mathf.Abs(self.Position - other.Position) > 1)
                    {
                        AppendLog(self.NameZh + "的攻擊打空了（距離太遠）。");
                        break;
                    }
                    int dmg = ActionResolver.ComputeAttackDamage(self, other, heavy, weaponBonus);
                    string dir = ActionResolver.DirectionLabelZh(self, other);
                    int lost = other.ApplyDamage(dmg);
                    AppendLog(self.NameZh + "發動" + (heavy ? "重擊" : "攻擊") + "（" + dir + "×）造成 " + dmg + " 傷害" +
                              (lost < dmg ? "（擋去 " + (dmg - lost) + "）" : "") + "。");
                    break;
                }
                case DieFace.Defense:
                {
                    int blk = self.DefensePower + 2;
                    self.GainBlock(blk);
                    AppendLog(self.NameZh + "進入防禦，獲得 " + blk + " 格擋。");
                    break;
                }
                case DieFace.Heal:
                {
                    int amt = 4;
                    self.Hp = Mathf.Min(self.MaxHp, self.Hp + amt);
                    if (isPlayer) Progress.Heal(amt);
                    AppendLog(self.NameZh + "回復 " + amt + " 生命。");
                    break;
                }
                case DieFace.Move:
                {
                    int dir = (int)self.Facing;
                    int next = Mathf.Clamp(self.Position + dir, 0, ActionResolver.LaneSize - 1);
                    if (next == self.Position)
                        AppendLog(self.NameZh + "無法再向該方向移動。");
                    else
                    {
                        self.Position = next;
                        AppendLog(self.NameZh + "移動到位置 " + (self.Position + 1) + "。");
                    }
                    break;
                }
                case DieFace.Turn:
                {
                    self.Facing = self.Facing == Facing.Right ? Facing.Left : Facing.Right;
                    AppendLog(self.NameZh + "轉身，改為面向" + (self.Facing == Facing.Right ? "右" : "左") + "。");
                    break;
                }
                case DieFace.Blank:
                default:
                    AppendLog(self.NameZh + "的空白面沒有作用。");
                    break;
            }
        }

        void EndVictory()
        {
            AppendLog("勝利！");
            Progress.Hp = Player.Hp;
            int xp = IsBoss ? 20 : IsElite ? 12 : 6;
            int gold = IsBoss ? 25 : IsElite ? 12 : 5;
            Progress.GainXp(xp);
            Progress.Gold += gold;
            Progress.NodesCleared++;
            Phase = CombatPhase.CheckEnd;
            OnCombatEnded?.Invoke();
        }

        static string DescribeRoll(List<DieFace> roll)
        {
            var sb = new StringBuilder();
            for (int i = 0; i < roll.Count; i++)
            {
                if (i > 0) sb.Append("、");
                sb.Append(DiceRoller.FaceNameZh(roll[i]));
            }
            return sb.ToString();
        }

        void AppendLog(string line)
        {
            LogZh = line + "\n" + LogZh;
            if (LogZh.Length > 800) LogZh = LogZh.Substring(0, 800);
        }
    }
}
