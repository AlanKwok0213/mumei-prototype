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
        public bool NeedsTarget => (SwordCount > 0 || PendingActions.Contains(DieFace.HeavyStrike)) && Player != null && Player.CanAttack;
        public string LogZh = "";
        public PlayerProgress Progress;
        public bool IsElite;
        public bool IsBoss;
        public readonly List<EquipmentItem> LootPool = new List<EquipmentItem>();
        public string LastStrippedZh = "";
        public Action<FighterActor, BodyPart, EquipmentItem> OnGearStripped;

        public bool SpecialReady => IsBoss && Round % 3 == 0 && !Enemy.Disarmed && Enemy.HasActiveWeapon;
        public string Intent => !SpecialReady ? "" : Progress.CurrentAct == 1 ? "獵首斬 · 右臂" :
            Progress.CurrentAct == 2 ? "葬鐘 · 重擊左腳" : "吞兵 · 重擊軀幹";
        public int VictoryGold => IsBoss ? 25 : IsElite ? 12 : 5;
        public Action OnCombatEnded;
        public Func<string, Sprite> LoadSprite;

        public void StartCombat(PlayerProgress progress, bool elite, bool boss, Func<string, Sprite> loadSprite)
        {
            Progress = progress;
            IsElite = elite;
            IsBoss = boss;
            LoadSprite = loadSprite;
            LogZh = "";
            LootPool.Clear();
            LastStrippedZh = "";

            Player = new FighterActor
            {
                NameZh = progress.HeroNameZh,
                MissingLimbs = progress.MissingLimbs,
                Wounds = progress.BodyWounds,
                IsPlayer = true,
                RigPreset = "prisoner",
                MaxHp = progress.Hp > 0 ? progress.MaxHp : 30,
                Hp = progress.Hp,
                Facing = Facing.Right,
                AttackPower = 4,
                DefensePower = 2 + progress.ArmorBlock,
                EquipHelmet = progress.Helmet,
                EquipArmor = progress.Armor,
                EquipUnderclothes = progress.Underclothes,
                EquipWeapon = progress.Weapon,
                EquipShield = progress.Shield,
                EquipBoots = progress.Boots,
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
                Facing = Facing.Left,
                AttackPower = eAtk,
                DefensePower = elite || boss ? 3 : 1,
                IdleSprite = loadSprite(boss ? "hunter_" + progress.CurrentAct : elite ? "ashen_european" : "ashen_chinese")
            };

            SetupEnemyLoadout(boss ? "boss" : elite ? "sentinel" : "bandit");

            Dice.SetFaces(progress.BuildDieFaces());
            Phase = CombatPhase.PlayerRoll;
            PendingActions.Clear();
            Round = 1;
            AppendLog(boss ? "頭目戰開始！" : elite ? "精銳出現！" : "正面對決開始！");
        }

        public void SetupEnemyLoadout(string preset)
        {
            if (Enemy == null) return;
            Enemy.RigPreset = preset;
            switch (preset)
            {
                case "hero":
                    Enemy.EquipHelmet = EquipmentItem.HeroHelm();
                    Enemy.EquipArmor = EquipmentItem.HeroArmor();
                    Enemy.EquipWeapon = EquipmentItem.HeroGreatsword();
                    Enemy.EquipShield = EquipmentItem.RoundShield();
                    Enemy.EquipBoots = EquipmentItem.TravelerBoots();
                    break;
                case "merchant":
                    Enemy.EquipHelmet = EquipmentItem.PeasantHood();
                    Enemy.EquipUnderclothes = EquipmentItem.PeasantTunic();
                    Enemy.EquipWeapon = EquipmentItem.Starter("chinese");
                    Enemy.EquipBoots = EquipmentItem.TravelerBoots();
                    break;
                case "boss":
                    Enemy.EquipHelmet = EquipmentItem.HeroHelm();
                    Enemy.EquipArmor = EquipmentItem.HeroArmor();
                    Enemy.EquipWeapon = EquipmentItem.MeibingKatana();
                    Enemy.EquipShield = null;
                    Enemy.EquipBoots = EquipmentItem.TravelerBoots();
                    break;
                case "sentinel":
                    Enemy.EquipHelmet = EquipmentItem.Armor(true);
                    Enemy.EquipArmor = EquipmentItem.Armor(false);
                    Enemy.EquipWeapon = EquipmentItem.LongBlade();
                    Enemy.EquipShield = EquipmentItem.RoundShield();
                    Enemy.EquipBoots = EquipmentItem.TravelerBoots();
                    break;
                default: // bandit
                    Enemy.EquipHelmet = EquipmentItem.PeasantHood();
                    Enemy.EquipUnderclothes = EquipmentItem.PeasantTunic();
                    Enemy.EquipWeapon = EquipmentItem.BanditBlade();
                    Enemy.EquipShield = null;
                    Enemy.EquipBoots = EquipmentItem.TravelerBoots();
                    break;
            }
            Enemy.DefensePower = 1 + Enemy.EquipDefenseBonus;
        }

        public void SyncPlayerEquipment()
        {
            if (Player == null || Progress == null) return;
            Player.MissingLimbs = Progress.MissingLimbs;
            Player.EquipHelmet = Progress.Helmet;
            Player.EquipArmor = Progress.Armor;
            Player.EquipUnderclothes = Progress.Underclothes;
            Player.EquipWeapon = Progress.Weapon;
            Player.EquipShield = Progress.Shield;
            Player.EquipBoots = Progress.Boots;
            Player.DefensePower = 2 + Progress.ArmorBlock;
        }

        public void BeginPlayerRoll()
        {
            if (Phase != CombatPhase.PlayerRoll) return;
            Player.ResetBlock();
            Player.FocusBonus = 0;
            SyncPlayerEquipment();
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
            LastStrippedZh = "";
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
            Enemy.FocusBonus = 0;
            float roll = UnityEngine.Random.value;
            if (!Enemy.CanAttack)
            {
                AppendLog(Enemy.NameZh + "雙臂皆斷，只能勉強防禦。");
                ResolveFace(Enemy, Player, DieFace.Defense, false);
            }
            else if (SpecialReady)
            {
                AppendLog(Intent);
                var part = Progress.CurrentAct == 1 ? BodyPart.RightArm : Progress.CurrentAct == 2 ? BodyPart.LeftLeg : BodyPart.Torso;
                ResolveFace(Enemy, Player, DieFace.HeavyStrike, false, part);
            }
            else if (roll < 0.25f)
            {
                ResolveFace(Enemy, Player, DieFace.Defense, false);
            }
            else
            {
                ResolveFace(Enemy, Player, DieFace.Attack, false, (BodyPart)UnityEngine.Random.Range(0, FighterActor.PartCount));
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

        public EquipmentItem TryStripEnemyGear(FighterActor enemy, BodyPart target, bool guaranteed)
        {
            if (enemy == null || enemy.IsPlayer) return null;
            EquipmentItem stripped = null;
            switch (target)
            {
                case BodyPart.RightArm:
                    if (enemy.HasActiveWeapon && (guaranteed || UnityEngine.Random.value < 0.48f))
                    {
                        stripped = enemy.EquipWeapon;
                        enemy.EquipWeapon = EquipmentItem.Fist();
                        enemy.Disarmed = true;
                    }
                    break;
                case BodyPart.LeftArm:
                    if (enemy.HasActiveShield && (guaranteed || UnityEngine.Random.value < 0.48f))
                    {
                        stripped = enemy.EquipShield;
                        enemy.EquipShield = null;
                    }
                    break;
                case BodyPart.Head:
                    if (enemy.EquipHelmet != null && (guaranteed || UnityEngine.Random.value < 0.42f))
                    {
                        stripped = enemy.EquipHelmet;
                        enemy.EquipHelmet = null;
                    }
                    break;
                case BodyPart.Torso:
                    if (enemy.EquipArmor != null && (guaranteed || UnityEngine.Random.value < 0.38f))
                    {
                        stripped = enemy.EquipArmor;
                        enemy.EquipArmor = null;
                    }
                    else if (enemy.EquipUnderclothes != null && (guaranteed || UnityEngine.Random.value < 0.32f))
                    {
                        stripped = enemy.EquipUnderclothes;
                        enemy.EquipUnderclothes = null;
                    }
                    break;
                case BodyPart.RightLeg:
                case BodyPart.LeftLeg:
                    if (enemy.EquipBoots != null && (guaranteed || UnityEngine.Random.value < 0.42f))
                    {
                        stripped = enemy.EquipBoots;
                        enemy.EquipBoots = null;
                    }
                    break;
            }

            if (stripped != null)
            {
                enemy.DefensePower = 1 + enemy.EquipDefenseBonus;
                LootPool.Add(stripped);
                LastStrippedZh = stripped.NameZh;
                string extra = target == BodyPart.RightArm ? " 敵人轉為空手拳擊！" : "";
                AppendLog("擊落了" + enemy.NameZh + "的【" + stripped.NameZh + "】！" + extra);
                OnGearStripped?.Invoke(enemy, target, stripped);
            }
            return stripped;
        }

        void ResolveFace(FighterActor self, FighterActor other, DieFace face, bool isPlayer,
            BodyPart target = BodyPart.Torso, bool combo = false)
        {
            switch (face)
            {
                case DieFace.Attack:
                case DieFace.HeavyStrike:
                {
                    if (!self.CanAttack)
                    {
                        AppendLog(self.NameZh + "雙臂皆斷，無法揮拳或持武攻擊！");
                        break;
                    }
                    bool heavy = face == DieFace.HeavyStrike;
                    if (other.Missing(target)) target = BodyPart.Torso;
                    if (UnityEngine.Random.Range(0, 100) >= FighterActor.Accuracy(target))
                    {
                        AppendLog(self.NameZh + " 未命中");
                        break;
                    }

                    bool unarmed = isPlayer ? Progress.IsUnarmed : !self.HasActiveWeapon;
                    int weaponBonus = isPlayer ? Progress.WeaponBonus : self.EquipAttackBonus;
                    int dmg;
                    if (unarmed)
                    {
                        int fistBase = Mathf.Max(2, self.AttackPower - 1 + self.FocusBonus + (isPlayer ? Progress.FistBonus : 0) + (heavy ? 2 : 0));
                        bool oneArmOnly = self.Missing(BodyPart.RightArm) || self.Missing(BodyPart.LeftArm);
                        if (oneArmOnly) fistBase = Mathf.Max(1, fistBase - 1);
                        dmg = Mathf.Max(1, fistBase);
                    }
                    else
                    {
                        dmg = ActionResolver.ComputeAttackDamage(self, other, heavy, weaponBonus);
                    }
                    self.FocusBonus = 0;
                    if (combo) dmg = dmg * 2 + 2;

                    int lost = other.ApplyDamage(dmg);
                    if (lost > 0)
                    {
                        int wounds = ++other.Wounds[(int)target];
                        bool severedNow = false;
                        if ((int)target >= (int)BodyPart.RightArm && wounds >= 3 && !other.Missing(target))
                        {
                            other.MissingLimbs |= 1 << (int)target;
                            severedNow = true;
                            AppendLog(other.NameZh + "斷肢！");
                            if (other.IsPlayer)
                            {
                                Progress.MissingLimbs = other.MissingLimbs;
                                SyncPlayerEquipment();
                                Dice.SetFaces(Progress.BuildDieFaces());
                            }
                        }
                        if (!other.IsPlayer)
                        {
                            TryStripEnemyGear(other, target, severedNow);
                        }
                    }
                    string style = unarmed ? "空手拳擊" : (combo ? "連擊" : heavy ? "重擊" : "斬擊");
                    AppendLog(self.NameZh + "衝刺發動" + style + "，造成 " + lost + " 傷害" +
                              (lost < dmg ? "（擋去 " + (dmg - lost) + "）" : "") + "。");
                    break;
                }
                case DieFace.Defense:
                {
                    int blk = self.DefensePower + 2;
                    if (isPlayer && Progress.HasShield) blk += Progress.Shield.DefenseBonus;
                    if (!isPlayer && self.HasActiveShield) blk += self.EquipShield.DefenseBonus;
                    if (self.Missing(BodyPart.LeftArm)) blk /= 2;
                    self.GainBlock(blk);
                    AppendLog(self.NameZh + "舉架防禦，獲得 " + blk + " 格擋。");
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
                case DieFace.Move: // 閃避 (Agile Evade Guard — no tile movement!)
                {
                    int evadeBlk = self.Missing(BodyPart.LeftLeg) || self.Missing(BodyPart.RightLeg) ? 2 : 3;
                    self.GainBlock(evadeBlk);
                    AppendLog(self.NameZh + "側身閃避，獲得 " + evadeBlk + " 靈巧格擋。");
                    break;
                }
                case DieFace.Turn: // 蓄勢 (Focus Stance — +2 next strike damage!)
                {
                    self.FocusBonus += 2;
                    AppendLog(self.NameZh + "沉肩蓄勢，下次攻擊傷害 +2。");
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
            Progress.Gold += VictoryGold;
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
