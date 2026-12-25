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
        public List<DieFace> PendingActions => Dice.CurrentRoll;
        public int Round { get; private set; }
        public int SwordCount => PendingActions.FindAll(f => f == DieFace.Attack).Count;
        public bool NeedsTarget => SwordCount > 0 || PendingActions.Contains(DieFace.HeavyStrike);
        public string LogZh = "";
        public PlayerProgress Progress;
        public bool IsElite;
        public bool IsBoss;
        public bool SpecialReady => IsBoss && Round % 3 == 0 && !Enemy.Disarmed &&
            Mathf.Abs(Enemy.Position - Player.Position) <= 1;
        public string Intent => !SpecialReady ? "" : Progress.CurrentAct == 1 ? "獵首斬 · 右臂" :
            Progress.CurrentAct == 2 ? "葬鐘 · 重擊雙腿" : "吞兵 · 重擊軀幹";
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
                MissingLimbs = progress.MissingLimbs,
                IsPlayer = true,
                MaxHp = progress.Hp > 0 ? progress.MaxHp : 30,
                Hp = progress.Hp,
                Position = 1,
                Facing = Facing.Right,
                AttackPower = 4,
                DefensePower = 2 + progress.ArmorBlock,
                IdleSprite = loadSprite(progress.Portrait),
                AttackSprite = loadSprite("samurai_attack")
            };

            bool final = boss && progress.CurrentAct == 3;
            int eHp = final ? 48 : boss ? 32 + progress.CurrentAct * 4 : (elite ? 24 : 14) + 2 * (progress.CurrentAct - 1);
            int eAtk = boss ? 7 : elite ? 5 : 3;
            Enemy = new FighterActor
            {
                NameZh = final ? "吞兵王" : boss ? "吞兵餘影" : elite ? "鐵面侍" : "野盜",
                IsPlayer = false,
                MaxHp = eHp,
                Hp = eHp,
                Position = 3,
                Facing = Facing.Left,
                AttackPower = eAtk,
                DefensePower = elite || boss ? 3 : 1,
                IdleSprite = loadSprite(boss ? "hunter_" + progress.CurrentAct : elite ? "ashen_european" : "ashen_chinese")
            };

            Dice.SetFaces(progress.BuildDieFaces());
            Phase = CombatPhase.PlayerRoll;
            PendingActions.Clear();
            Round = 1;
            AppendLog(boss ? "頭目戰開始！" : elite ? "精銳出現！" : "戰鬥開始！");
        }

        public void BeginPlayerRoll()
        {
            if (Phase != CombatPhase.PlayerRoll) return;
            Player.ResetBlock();
            Player.DefensePower = 2 + Progress.ArmorBlock;
            Dice.SetFaces(Progress.BuildDieFaces());
            Dice.WeaponFaces.Clear();
            if (Progress.HasWeapon) Dice.WeaponFaces.Add(Progress.Weapon.UpgradeFace);
            if (Progress.HasSecondWeapon) Dice.WeaponFaces.Add(Progress.SecondWeapon.UpgradeFace);
            Dice.TradeFace = Progress.HasJob ? Progress.Job.UpgradeFace : (DieFace?)null;
            Dice.RerollGranted = Progress.HasWeapon || Progress.HasJob;
            var roll = Dice.Roll(Progress.DiceCount);
            Phase = CombatPhase.PlayerAssign;
            AppendLog("擲骰：" + DescribeRoll(roll) + (Dice.RerollGranted ? "（可重擲一次）" : "（無重擲）"));
        }

        public bool TryReroll()
        {
            if (Phase != CombatPhase.PlayerAssign || !Dice.TryReroll()) return false;
            AppendLog("重擲：" + DescribeRoll(PendingActions));
            return true;
        }

        public void ResolvePlayerActionsInOrder(BodyPart target, bool combo)
        {
            if (Phase != CombatPhase.PlayerAssign) return;
            Phase = CombatPhase.PlayerResolve;
            int paired = combo && SwordCount >= 2 ? 2 : 0;
            foreach (var face in PendingActions)
            {
                if (!Enemy.IsAlive) break;
                if (face == DieFace.Attack && paired > 0)
                {
                    if (paired-- == 1) continue;
                    ResolveFace(Player, Enemy, face, true, target, true);
                }
                else ResolveFace(Player, Enemy, face, true, target);
            }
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
            float roll = UnityEngine.Random.value;
            if (Enemy.Disarmed && !Enemy.Missing(BodyPart.RightArm))
            {
                Enemy.Disarmed = false;
                AppendLog(Enemy.NameZh + "拾回武器。");
            }
            else if (Mathf.Abs(Enemy.Position - Player.Position) > 1)
            {
                Enemy.Facing = Enemy.Position > Player.Position ? Facing.Left : Facing.Right;
                ResolveFace(Enemy, Player, DieFace.Move, false);
            }
            else if ((Player.Position - Enemy.Position) * (int)Enemy.Facing < 0)
            {
                ResolveFace(Enemy, Player, DieFace.Turn, false);
            }
            else if (SpecialReady)
            {
                AppendLog(Intent);
                var part = Progress.CurrentAct == 1 ? BodyPart.RightArm : Progress.CurrentAct == 2 ? BodyPart.Legs : BodyPart.Torso;
                ResolveFace(Enemy, Player, DieFace.HeavyStrike, false, part);
            }
            else if (roll < 0.25f)
            {
                ResolveFace(Enemy, Player, DieFace.Defense, false);
            }
            else
            {
                ResolveFace(Enemy, Player, DieFace.Attack, false, (BodyPart)UnityEngine.Random.Range(0, 5));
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
            Round++;
        }

        void ResolveFace(FighterActor self, FighterActor other, DieFace face, bool isPlayer,
            BodyPart target = BodyPart.Torso, bool combo = false)
        {
            int weaponBonus = isPlayer ? Progress.WeaponBonus : 0;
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
                    if (other.Missing(target)) target = BodyPart.Torso;
                    if (UnityEngine.Random.Range(0, 100) >= FighterActor.Accuracy(target))
                    {
                        AppendLog(self.NameZh + " 未命中");
                        break;
                    }
                    int dmg = ActionResolver.ComputeAttackDamage(self, other, heavy, weaponBonus);
                    if (self.Disarmed || self.Missing(BodyPart.RightArm)) dmg = Mathf.Max(1, dmg / 2);
                    if (combo) dmg = dmg * 2 + 2;
                    string dir = ActionResolver.DirectionLabelZh(self, other);
                    int lost = other.ApplyDamage(dmg);
                    if (lost > 0)
                    {
                        int wounds = ++other.Wounds[(int)target];
                        if (!other.IsPlayer && target == BodyPart.RightArm && !other.Disarmed)
                        {
                            other.Disarmed = true;
                            AppendLog(other.NameZh + "掉落武器。");
                        }
                        if ((int)target >= (int)BodyPart.RightArm && wounds >= 3)
                        {
                            other.MissingLimbs |= 1 << (int)target;
                            AppendLog(other.NameZh + "斷肢！");
                            if (other.IsPlayer)
                            {
                                Progress.MissingLimbs = other.MissingLimbs;
                                Dice.SetFaces(Progress.BuildDieFaces());
                            }
                        }
                    }
                    AppendLog(self.NameZh + "發動" + (combo ? "連擊" : heavy ? "重擊" : "攻擊") + "（" + dir + "）造成 " + lost + " 傷害" +
                              (lost < dmg ? "（擋去 " + (dmg - lost) + "）" : "") + "。");
                    break;
                }
                case DieFace.Defense:
                {
                    int blk = self.DefensePower + 2;
                    if (isPlayer && Progress.HasShield) blk += Progress.Shield.DefenseBonus;
                    if (self.Missing(BodyPart.LeftArm)) blk /= 2;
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
                    if (self.Missing(BodyPart.Legs) && Round % 2 == 0)
                    {
                        AppendLog(self.NameZh + "腿傷未癒，只能隔回合移動。");
                        break;
                    }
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
            int gold = IsBoss ? 25 : IsElite ? 12 : 5;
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
