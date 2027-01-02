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
        public int ActiveCount(DieFace face)
        {
            int count = 0;
            for (int i=0;i<PendingActions.Count;i++)
                if ((i<3 || Dice.Locked.Contains(i)) && PendingActions[i]==face) count++;
            return count;
        }
        public int SwordCount => ActiveCount(DieFace.Attack);
        public bool NeedsTarget => (SwordCount > 0 || ActiveCount(DieFace.HeavyStrike)>0) && Player != null && Player.CanAttack;
        public string LogZh = "";
        public PlayerProgress Progress;
        public bool IsElite;
        public bool IsBoss;
        public readonly List<EquipmentItem> LootPool = new List<EquipmentItem>();
        public string LastStrippedZh = "";
        public Action<FighterActor, BodyPart, EquipmentItem> OnGearStripped;

        bool Gatekeeper => IsBoss && Progress.CurrentAct == 1;
        bool evade;
        int playerCounter, enemyCounter;
        public readonly List<(bool player, string label, int damage, int playerBlock, int enemyBlock)> Exchanges = new();
        public readonly DiceRoller EnemyDice = new();
        public DieFace[] EnemyInitialRoll { get; private set; }
        public int EnemyTurnStart { get; private set; }

        void RecordExchange(bool player, string label, int damage = 0) =>
            Exchanges.Add((player, label, damage, Player.Block, Enemy.Block));
        public bool SpecialReady => Gatekeeper || (IsBoss && Round % 3 == 0 && !Enemy.Disarmed && Enemy.HasActiveWeapon);
        public string Intent => !SpecialReady ? "" : Gatekeeper ?
            (!Enemy.CanAttack ? "防禦" : Round % 3 == 1 ? "重擊 12 · 右臂" : Round % 3 == 2 ? "連擊 4 × 3 · 軀幹" : Enemy.HasActiveShield ? "盾反 · 格擋 8，完全格擋反擊 4 一次" : "防禦") :
            Progress.CurrentAct == 2 ? "葬鐘 · 重擊左腳" : "吞兵 · 重擊軀幹";
        public string Preview
        {
            get
            {
                if (Phase != CombatPhase.PlayerAssign || Player == null) return "";
                int hits = 0, block = 0;
                var notes = new StringBuilder();
                for (int i = 0; i < PendingActions.Count; i++)
                {
                    var face = PendingActions[i];
                    if (face == DieFace.Blank) continue;
                    var item = Dice.Source(i);
                    if (i >= 3 && !Dice.Locked.Contains(i))
                    {
                        notes.Append(" · 未鎖定：" + (item != null && item.SkillName != "" ? item.SkillName : DiceRoller.FaceNameZh(face)));
                        continue;
                    }
                    if (item != null && item.SkillName != "") notes.Append(" · " + item.SkillName);
                    if (face == DieFace.Attack || face == DieFace.HeavyStrike) hits++;
                    if (face == DieFace.Defense) block += item?.Id == "round_shield" ? 4 : DefenseBlock(Player);
                    if (face == DieFace.Move && item?.Id != "boots") block += MoveBlock(Player);
                }
                return $"預計 {(Player.CanAttack ? hits : 0)} 擊 · 格擋 {block}" + notes;
            }
        }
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
                NameZh = final ? "吞兵王" : Gatekeeper ? "守門獄卒" : boss ? "吞兵餘影" : elite ? "鐵面侍" : "野盜",
                IsPlayer = false,
                MaxHp = eHp,
                Hp = eHp,
                Facing = Facing.Left,
                AttackPower = eAtk,
                DefensePower = elite || boss ? 3 : 1,
                IdleSprite = loadSprite(boss ? "hunter_" + progress.CurrentAct : elite ? "ashen_european" : "ashen_chinese")
            };

            SetupEnemyLoadout(boss ? "boss" : elite ? "sentinel" : "bandit");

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
                    Enemy.EquipShield = Gatekeeper ? EquipmentItem.RoundShield() : null;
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
            evade = false;
            playerCounter = enemyCounter = 0;
            if (Gatekeeper && Enemy.HasActiveShield && Round % 3 == 0)
            {
                Enemy.GainBlock(8);
                enemyCounter = 4;
            }
            Dice.Configure(Progress);
            var roll = Dice.Roll(Progress.DiceCount);
            Phase = CombatPhase.PlayerAssign;
            AppendLog("擲骰：" + DescribeRoll(roll) + "（可重擲一次）");
        }

        public bool TryReroll()
        {
            if (Phase != CombatPhase.PlayerAssign || !Dice.TryReroll()) return false;
            AppendLog("重擲：" + DescribeRoll(PendingActions));
            return true;
        }

        public void ResolvePlayerActionsInOrder(BodyPart target)
        {
            if (Phase != CombatPhase.PlayerAssign) return;
            Phase = CombatPhase.PlayerResolve;
            Exchanges.Clear();
            EnemyInitialRoll = null;
            LastStrippedZh = "";
            // Prepare defensive reactions before the opening cut can trigger a counter.
            int drawCuts = 0;
            for (int i = 3; i < PendingActions.Count; i++)
            {
                if (!Dice.Locked.Contains(i) || PendingActions[i] == DieFace.Blank) continue;
                switch (Dice.Source(i)?.TypeId)
                {
                    case "wooden_blade": drawCuts++; break;
                    case "round_shield": playerCounter = 4; Player.GainBlock(4); AppendLog("盾反：格擋 +4。"); break;
                    case "boots": evade = true; AppendLog("側步準備。"); break;
                }
            }
            if (enemyCounter != 0) RecordExchange(false,"舉盾");
            if (playerCounter != 0) RecordExchange(true,"舉盾");
            for (int i = 0; i < drawCuts && Player.IsAlive && Enemy.IsAlive; i++)
                ResolveFace(Player, Enemy, DieFace.HeavyStrike, true, target, ignoreBlock: 2);
            for (int i=0;i<PendingActions.Count;i++)
            {
                if (i>=3 && !Dice.Locked.Contains(i)) continue;
                var face = PendingActions[i];
                if (!Enemy.IsAlive || !Player.IsAlive) break;
                if (Dice.Source(i)?.SkillName.Length > 0) continue;
                ResolveFace(Player, Enemy, face, true, target);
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
            EnemyTurnStart = Exchanges.Count;
            Enemy.ResetBlock();
            Enemy.FocusBonus = 0;
            if (!Player.IsAlive) { EndDefeat(); return; }
            bool scripted = SpecialReady;
            bool wantsDefense = !Enemy.CanAttack || (Gatekeeper && Round % 3 == 0) || (!scripted && Enemy.Hp * 2 <= Enemy.MaxHp);
            int count = scripted || !Enemy.CanAttack ? 1 : 3;
            EnemyInitialRoll = EnemyDice.Roll(count).ToArray();
            var preferred = wantsDefense ? DieFace.Defense : DieFace.Attack;
            for (int i = 0; i < count; i++)
                if (EnemyDice.CurrentRoll[i] == preferred) EnemyDice.Locked.Add(i);
            EnemyDice.TryReroll();
            AppendLog(Enemy.NameZh + "擲骰：" + DescribeRoll(EnemyDice.CurrentRoll));
            if (!Enemy.CanAttack)
            {
                AppendLog(Enemy.NameZh + "雙臂皆斷，只能勉強防禦。");
                ResolveFace(Enemy, Player, DieFace.Defense, false);
            }
            else if (Gatekeeper)
            {
                AppendLog(Intent);
                if (Round % 3 == 1)
                    ResolveFace(Enemy, Player, DieFace.HeavyStrike, false, BodyPart.RightArm, 12);
                else if (Round % 3 == 2)
                    for (int i = 0; i < 3 && Player.IsAlive && Enemy.IsAlive; i++)
                        ResolveFace(Enemy, Player, DieFace.Attack, false, BodyPart.Torso, 4);
                else if (!Enemy.HasActiveShield)
                    ResolveFace(Enemy, Player, DieFace.Defense, false);
            }
            else if (SpecialReady)
            {
                AppendLog(Intent);
                var part = Progress.CurrentAct == 2 ? BodyPart.LeftLeg : BodyPart.Torso;
                ResolveFace(Enemy, Player, DieFace.HeavyStrike, false, part);
            }
            if (Enemy.CanAttack)
            {
                foreach (var face in EnemyDice.CurrentRoll)
                {
                    if (!Player.IsAlive || !Enemy.IsAlive) break;
                    ResolveFace(Enemy, Player, face, false);
                }
            }

            if (!Player.IsAlive) { EndDefeat(); return; }
            if (!Enemy.IsAlive) { EndVictory(); return; }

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

        void EndDefeat()
        {
            Progress.Hp = 0;
            AppendLog("你倒下了……");
            Phase = CombatPhase.CheckEnd;
            OnCombatEnded?.Invoke();
        }

        int DefenseBlock(FighterActor self)
        {
            int blk = self.DefensePower + 2;
            if (self.IsPlayer && Progress.HasShield) blk += Progress.Shield.DefenseBonus;
            if (!self.IsPlayer && self.HasActiveShield) blk += self.EquipShield.DefenseBonus;
            return self.Missing(BodyPart.LeftArm) ? blk / 2 : blk;
        }

        static int MoveBlock(FighterActor self) =>
            self.Missing(BodyPart.LeftLeg) || self.Missing(BodyPart.RightLeg) ? 2 : 3;

        void ResolveFace(FighterActor self, FighterActor other, DieFace face, bool isPlayer,
            BodyPart target = BodyPart.Torso, int fixedDamage = 0, int ignoreBlock = 0)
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
                        RecordExchange(isPlayer,"未命中");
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

                    if (fixedDamage > 0) dmg = fixedDamage;
                    if (ignoreBlock > 0) AppendLog("居合斬：首擊無視 2 格擋。");
                    int lost = Hit(other, dmg, ignoreBlock);
                    RecordExchange(isPlayer,lost<0 ? "側步" : lost==0 ? "格擋" : ignoreBlock>0 ? "居合斬" :
                        heavy ? "重擊" : "攻擊",Mathf.Max(0,lost));
                    if (lost < 0) break;
                    if (lost == 0)
                    {
                        int counter = isPlayer ? enemyCounter : playerCounter;
                        if (counter > 0)
                        {
                            if (isPlayer) enemyCounter = 0; else playerCounter = 0;
                            int reflected = Hit(self, counter, 0);
                            RecordExchange(!isPlayer,reflected<0 ? "側步" : "盾反",Mathf.Max(0,reflected));
                            if (reflected >= 0) AppendLog(other.NameZh + "盾反造成 " + reflected + " 傷害。");
                        }
                    }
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
                            }
                        }
                        if (!other.IsPlayer)
                        {
                            TryStripEnemyGear(other, target, severedNow);
                        }
                    }
                    string style = unarmed ? "空手拳擊" : heavy ? "重擊" : "斬擊";
                    AppendLog(self.NameZh + "衝刺發動" + style + "，造成 " + lost + " 傷害" +
                              (lost < dmg ? "（擋去 " + (dmg - lost) + "）" : "") + "。");
                    break;
                }
                case DieFace.Defense:
                {
                    int blk = DefenseBlock(self);
                    self.GainBlock(blk);
                    RecordExchange(isPlayer,"舉盾");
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
                    int evadeBlk = MoveBlock(self);
                    self.GainBlock(evadeBlk);
                    RecordExchange(isPlayer,"舉盾");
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

        int Hit(FighterActor defender, int damage, int ignoreBlock)
        {
            if (!defender.IsPlayer || !evade) return defender.ApplyDamage(damage, ignoreBlock);
            evade = false;
            AppendLog("側步避開攻擊！");
            return -1;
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
