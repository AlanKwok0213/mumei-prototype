using System;
using System.Collections;
using System.IO;
using System.Linq;
using System.Reflection;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.UI;
using UnityEngine.EventSystems;
using Random = UnityEngine.Random;

namespace Mumei.EditorTools
{
    public static class FirstAreaCapture
    {
        const string Key = "Mumei.FirstAreaCapture";
        const BindingFlags Flags = BindingFlags.Instance | BindingFlags.NonPublic | BindingFlags.Public;
        const int Slot = 4;
        static GameBootstrap game;
        static double deadline;

        public static void Run()
        {
            Require(Application.isBatchMode, "Batch mode only");
            var output = Environment.GetEnvironmentVariable("PAGE_OUT");
            Require(!string.IsNullOrWhiteSpace(output), "Set PAGE_OUT");
            Directory.CreateDirectory(output);
            EditorSceneManager.OpenScene("Assets/Scenes/Bootstrap.unity");
            SessionState.SetBool(Key, true);
            Resume();
            EditorApplication.EnterPlaymode();
        }

        [InitializeOnLoadMethod]
        static void Resume()
        {
            if (!SessionState.GetBool(Key, false)) return;
            EditorApplication.update -= Start;
            EditorApplication.update += Start;
            deadline = EditorApplication.timeSinceStartup + 240;
        }

        static void Start()
        {
            if (EditorApplication.timeSinceStartup > deadline)
            {
                Finish(new TimeoutException("First area capture timed out"));
                return;
            }
            if (!SessionState.GetBool(Key, false) || !EditorApplication.isPlaying ||
                Time.frameCount < 12 || !GameBootstrap.Instance) return;
            SessionState.EraseBool(Key);
            game = GameBootstrap.Instance;
            game.StartCoroutine(Guard(Sequence()));
        }

        static IEnumerator Guard(IEnumerator steps)
        {
            while (true)
            {
                try { if (!steps.MoveNext()) break; }
                catch (Exception e) { Finish(e); yield break; }
                yield return steps.Current;
            }
            Finish(null);
        }

        static void Finish(Exception error)
        {
            EditorApplication.update -= Start;
            SessionState.EraseBool(Key);
            if (error != null) Debug.LogException(error);
            Debug.Log("FIRST_AREA " + (error == null ? "PASS" : "FAIL"));
            EditorApplication.Exit(error == null ? 0 : 1);
        }

        static void Require(bool condition, string message)
        {
            if (!condition) throw new InvalidOperationException(message);
        }

        static T Field<T>(string name) => (T)typeof(GameBootstrap).GetField(name, Flags).GetValue(game);
        static void Call(string name, params object[] args) =>
            typeof(GameBootstrap).GetMethod(name, Flags).Invoke(game, args);

        static void Shot(string name)
        {
            typeof(PageRestyleCapture).GetMethod("Shot", BindingFlags.Static | BindingFlags.NonPublic)
                .Invoke(null, new object[] { "first_area_" + name });
            Debug.Log("FIRST_AREA screenshot " + name);
        }

        // Find a legal two-stop route: rest once, then patrol the cleared edge until interception.
        static int FindRoute(int act = 1)
        {
            for (int seed = 1; seed <= 512; seed++)
            {
                Random.InitState(seed);
                var map = new MapGenerator();
                map.GenerateIsland();
                var rest = map.Nodes.FirstOrDefault(n => n.Type == NodeType.Rest &&
                    map.Nodes[map.StartId].NextIds.Contains(n.Id) && n.NextIds.Contains(map.StartId));
                if (rest == null) continue;
                var player = JsonUtility.FromJson<PlayerProgress>(JsonUtility.ToJson(game.Progress));
                player.CurrentAct = act;
                for (int day = 1; day <= 30; day++)
                {
                    int next = day % 2 == 1 ? rest.Id : map.StartId;
                    Random.InitState(day);
                    map.Advance(player, next);
                    if (day >= 8 && map.Hunter < 0) break;
                    if (map.Hunter != next) continue;
                    Debug.Log($"FIRST_AREA seed={seed} rest={rest.Id} interception={day}");
                    Random.InitState(seed);
                    return rest.Id;
                }
            }
            throw new InvalidOperationException($"No patrol found for act {act}");
        }

        static void Equip(EquipmentItem item)
        {
            var p = game.Progress;
            Require(p.Inventory.Count(i => i.Id == item.Id) == 1 &&
                p.Positions.Any(pos => pos.Id == item.Id && pos.Area == Storage.Pack) &&
                p.MoveItem(item.Id, Storage.Gear, item.IsShield ? 1 : item.IsBoots ? 3 : 0, 0), "Cannot equip " + item.Id + ": " +
                string.Join(",",p.Positions.Select(pos=>$"{pos.Id}:{pos.Area}@{pos.X},{pos.Y}")));
        }

        static void Keep(CombatController combat)
        {
            var dice = combat.Dice;
            bool guarding = combat.Round % 3 != 0;
            for (int i = 0; i < dice.CurrentRoll.Count; i++)
            {
                var face = dice.CurrentRoll[i];
                if (face == DieFace.Attack || (i >= 3 && face != DieFace.Blank))
                    dice.Locked.Add(i);
                else if (guarding && face == DieFace.Defense)
                {
                    dice.Locked.Add(i);
                    guarding = false;
                }
            }
        }

        static void LockSkills(DiceRoller dice)
        {
            for (int i = 3; i < dice.CurrentRoll.Count; i++)
                if (dice.CurrentRoll[i] != DieFace.Blank) dice.Locked.Add(i);
        }

        // Rehearse on independent saves, then replay the same legal rolls in the live battle.
        static bool CheckHit(int act) => act > 1 && Environment.GetEnvironmentVariable("CAPTURE_HITS") == "1";

        static int BattleSeed(PlayerProgress player)
        {
            string save = JsonUtility.ToJson(player);
            for (int seed = 1000; seed <= 64000; seed += 1000)
            {
                var trial = new CombatController();
                var copy = JsonUtility.FromJson<PlayerProgress>(save);
                copy.ArrangeInventory();
                trial.StartCombat(copy, false, true, _ => null);
                for (int turn = 1; turn <= 30 && trial.Player.IsAlive && trial.Enemy.IsAlive; turn++)
                {
                    Random.InitState(seed + turn);
                    trial.BeginPlayerRoll();
                    Keep(trial);
                    Random.InitState(seed + turn + 100);
                    trial.TryReroll();
                    LockSkills(trial.Dice);
                    Random.InitState(seed + turn + 200);
                    trial.ResolvePlayerActionsInOrder(BodyPart.Torso);
                }
                if (trial.Player.IsAlive && !trial.Enemy.IsAlive && trial.Round >= 3 &&
                    (!CheckHit(player.CurrentAct) || trial.Player.Hp < player.Hp)) return seed;
            }
            throw new InvalidOperationException($"No winning replay found for act {player.CurrentAct}");
        }

        static IEnumerator Sequence()
        {
            var gear = new PlayerProgress();
            gear.Equip(EquipmentItem.WoodenBlade());
            gear.Equip(EquipmentItem.WoodenBlade());
            Require(gear.HasSecondWeapon && gear.DiceCount == 5 && gear.Positions.Count == 2, "Dual wield failed");
            gear.AddToPack(EquipmentItem.RoundShield());
            Require(!gear.MoveItem("round_shield", Storage.Gear, 2, 0), "Third hand accepted");
            var heavy = new PlayerProgress();
            heavy.Equip(EquipmentItem.HeroGreatsword());
            heavy.AddToPack(EquipmentItem.BanditBlade());
            Require(!heavy.MoveItem("bandit_blade", Storage.Gear, 2, 0) &&
                !heavy.MoveItem("hero_greatsword", Storage.Gear, 3, 0) &&
                !heavy.MoveItem("bandit_blade", Storage.Pack, 5, 0), "Hand or grid limit ignored");
            heavy.WaistBag = heavy.BackPack = true;
            heavy = JsonUtility.FromJson<PlayerProgress>(JsonUtility.ToJson(heavy));
            heavy.ArrangeInventory();
            Require(heavy.MoveItem("hero_greatsword", Storage.Gear, 3, 0) &&
                heavy.MoveItem("bandit_blade", Storage.Pack, 5, 0), "Expansion not restored");
            var wait = new WaitForSecondsRealtime(.85f);
            typeof(GameBootstrap).GetField("slot", Flags).SetValue(game, Slot);
            Call("CreatePrisoner");
            yield return wait;
            int rest = FindRoute();
            Call("Depart", "無銘");
            yield return wait;
            var fresh = game.Progress;
            Require(fresh.IsUnarmed && !fresh.Inventory.Any(i => i.IsWeapon), "Armed departure");
            Shot("01_departure");
            Call("LoadRun", Slot);
            yield return wait;
            var map = Field<MapGenerator>("_map");
            Require(game.Progress != fresh && game.Progress.IsUnarmed && game.Progress.CurrentAct == 1 &&
                map.Day == 0 && map.Nodes[rest].Available && map.Nodes[rest].Type == NodeType.Rest,
                "Departure reload failed");
            Random.InitState(1);
            Call("OnClickNode", rest);
            while (GameObject.Find("StageArrival")) yield return null;
            yield return wait;
            GameObject.Find("Btn_繼續").GetComponent<Button>().onClick.Invoke();
            yield return wait;
            Require(map.Day == 1 && map.Nodes[rest].Cleared, "Rest not completed");
            Call("ShowBag");
            yield return wait;
            Shot("02_claim");
            GameObject.Find("Btn_領取遺物").GetComponent<Button>().onClick.Invoke();
            yield return wait;
            Call("LoadRun", Slot);
            yield return wait;
            map = Field<MapGenerator>("_map");
            var p = game.Progress;
            Require(map.Day == 1 && map.FirstKitClaimed && p.IsUnarmed, "Claim checkpoint failed");
            int count = p.Inventory.Count;
            Call("ClaimFirstKit");
            Require(p.Inventory.Count == count, "Repeat kit claim succeeded");
            p.ArrangeInventory();
            Equip(EquipmentItem.WoodenBlade());
            Equip(EquipmentItem.RoundShield());
            Equip(EquipmentItem.TravelerBoots());
            Require(p.Weapon?.Id == EquipmentItem.WoodenBlade().Id &&
                p.Shield?.Id == EquipmentItem.RoundShield().Id &&
                p.Boots?.Id == EquipmentItem.TravelerBoots().Id, "Kit not equipped");
            Call("ShowBag");
            yield return wait;
            Shot("03_equipped");
            GameObject.Find("Btn_收起行囊").GetComponent<Button>().onClick.Invoke();
            yield return null;
            for (int day = 2; day <= 30; day++)
            {
                int next = day % 2 == 1 ? rest : map.StartId;
                Require(map.Nodes[next].Available, "Patrol edge unavailable");
                Random.InitState(day);
                Call("OnClickNode", next);
                yield return null;
                Require(map.Day == day && p.CurrentAct == 1, "Patrol diverged");
                if (map.Hunter == next) break;
            }
            yield return wait;
            while (GameObject.Find("StageArrival")) yield return null;
            var combat = Field<CombatController>("_combat");
            Require(combat.IsBoss && combat.Progress == p && p.CurrentAct == 1, "Not first boss");
            Shot("04_boss");
            if (Environment.GetEnvironmentVariable("CAPTURE_DOCK") == "1")
            {
                var dock = CheckDock(p);
                while (dock.MoveNext()) yield return dock.Current;
            }
            var preview = Field<TripoProtagonistPreview>("_tripoPreview");
            var bandit = new FighterActor { RigPreset = "bandit", EquipWeapon = EquipmentItem.BanditBlade() };
            typeof(TripoProtagonistPreview).GetMethod("ShowEnemy", Flags).Invoke(preview, new object[] { bandit, 453f, 1 });
            preview.ShowBody(gear);
            preview.PlayMove(PlayerMove.CombatIdle);
            yield return wait;
            Shot("04_dual_bandit");
            IEnumerator ExchangeShot(bool player, string label, string name)
            {
                typeof(TripoProtagonistPreview).GetMethod("Exchange", Flags).Invoke(preview, new object[] { player, label });
                yield return new WaitForSecondsRealtime(.25f);
                Shot("04_" + name);
                preview.PlayMove(PlayerMove.CombatIdle);
                typeof(TripoProtagonistPreview).GetMethod("EnemyMove", Flags).Invoke(preview, new object[] { PlayerMove.CombatIdle });
            }
            yield return ExchangeShot(true, "攻擊", "right");
            yield return ExchangeShot(true, "攻擊", "left");
            preview.ShowBody(heavy);
            yield return wait;
            Shot("04_heavy_bandit");
            void CheckGrip()
            {
                var model = (GameObject)typeof(TripoProtagonistPreview).GetField("_model", Flags).GetValue(preview);
                var bones = model.GetComponentsInChildren<Transform>(true);
                var sword = bones.First(b => b.name == "hero_greatsword");
                var wrist = bones.First(b => b.name == "Left_Hand");
                var finger = bones.First(b => b.name == "Left_MiddleProximal");
                var palm = sword.InverseTransformPoint(Vector3.Lerp(wrist.position, finger.position, .8f));
                Require(Vector3.Distance(palm, Vector3.back * .085f) < .035f, "Support hand missed grip: " + palm);
            }
            CheckGrip();
            yield return ExchangeShot(true, "攻擊", "chop");
            CheckGrip();
            Call("RefreshCombatView");
            yield return wait;
            yield return ExchangeShot(false, "格擋", "block");
            yield return ExchangeShot(true, "盾反", "counter");
            int lastAct = Environment.GetEnvironmentVariable("FULL_CAMPAIGN") == "1" ? 3 : 1;
            for (int act = 1; act <= lastAct; act++)
            {
                if (act > 1)
                {
                    Call("LoadRun", Slot);
                    yield return wait;
                    p = game.Progress;
                    if (CheckHit(act) && p.Shield != null)
                    {
                        p.ArrangeInventory();
                        for (int y = 0; y < PlayerProgress.Rows && p.Shield != null; y++)
                        for (int x = 0; x < p.Columns(Storage.Pack) && p.Shield != null; x++)
                            p.MoveItem(p.Shield.Id, Storage.Pack, x, y);
                        Require(p.Shield == null, "Cannot stow shield");
                    }
                    map = Field<MapGenerator>("_map");
                    Require(p.CurrentAct == act && map.Day == 0 && map.Nodes[rest].Available,
                        $"Act {act} checkpoint not restored");
                    for (int day=1;day<=30;day++)
                    {
                        int next = day % 2 == 1 ? rest : map.StartId;
                        Require(map.Nodes[next].Available, $"Act {act} day {day} unavailable");
                        Random.InitState(day);
                        Call("OnClickNode",next);
                        yield return null;
                        Require(map.Day == day && p.CurrentAct == act, $"Act {act} patrol diverged");
                        if (map.Hunter == next) break;
                        if (day != 1) continue;
                        while (GameObject.Find("StageArrival")) yield return null;
                        yield return wait;
                        GameObject.Find("Btn_繼續").GetComponent<Button>().onClick.Invoke();
                        yield return wait;
                    }
                    while (GameObject.Find("StageArrival")) yield return null;
                    yield return wait;
                    combat = Field<CombatController>("_combat");
                    Require(combat.IsBoss && combat.Progress == p &&
                        combat.Enemy.NameZh == (act == 2 ? "葬鐘守將" : "魔王・吞兵王"), $"Wrong act {act} boss");
                    Shot($"act{act}_boss");
                }
                var fight = FightBoss(p, combat, act);
                while (fight.MoveNext()) yield return fight.Current;
                if (act < lastAct) rest = FindRoute(act+1);
                GameObject.Find("BattleRewards").GetComponentInChildren<Button>().onClick.Invoke();
                yield return wait;
                if (act < 3)
                {
                    Require(p.CurrentAct == act+1, $"Did not advance from act {act}");
                    Shot(act == 1 ? "06_next_region" : "act3_departure");
                }
                else
                {
                    Require(GameObject.Find("WinBody") && GameObject.Find("JourneySummary") &&
                        GameObject.Find("Btn_回標題"), "Final victory screen missing");
                    Shot("ending");
                    Debug.Log("FULL_CAMPAIGN PASS");
                }
            }
            if (Environment.GetEnvironmentVariable("CAPTURE_FERRY_IAI") == "1")
            {
                var ferry = CaptureFerryIai();
                while (ferry.MoveNext()) yield return ferry.Current;
            }
            if (Environment.GetEnvironmentVariable("CAPTURE_STAGES") == "1")
            {
                var gallery = CaptureStages();
                while (gallery.MoveNext()) yield return gallery.Current;
            }
        }

        static IEnumerator CheckDock(PlayerProgress p)
        {
            var shield = p.Shield;
            var original = p.Positions.First(i => i.Id == shield.Id);
            int x = original.X, y = original.Y;
            bool waist = p.WaistBag, pack = p.BackPack;
            p.WaistBag = p.BackPack = true;
            Call("BuildDiceButtons", false);
            yield return null;
            var pointer = new PointerEventData(EventSystem.current);
            GameObject Point(string name)
            {
                Canvas.ForceUpdateCanvases();
                var target = GameObject.Find(name);
                pointer.position = RectTransformUtility.WorldToScreenPoint(null, target.transform.position);
                var hits = new System.Collections.Generic.List<RaycastResult>();
                EventSystem.current.RaycastAll(pointer, hits);
                Require(hits.Count > 0 && hits[0].gameObject == target, "Blocked dock target: " + name +
                    " hits=" + string.Join(",", hits.Select(h => h.gameObject.name)));
                return target;
            }
            void Move(string cell)
            {
                var tile = Point("Item_" + shield.Id);
                var rect = (RectTransform)tile.transform;
                pointer.position = RectTransformUtility.WorldToScreenPoint(null,
                    rect.TransformPoint(new Vector3(rect.rect.xMax - 12, rect.rect.yMin + 12)));
                ExecuteEvents.Execute(tile, pointer, ExecuteEvents.beginDragHandler);
                var dest = Point(cell);
                ExecuteEvents.Execute(tile, pointer, ExecuteEvents.dragHandler);
                ExecuteEvents.Execute(dest, pointer, ExecuteEvents.dropHandler);
                ExecuteEvents.Execute(tile, pointer, ExecuteEvents.endDragHandler);
            }
            int dx = shield.Width - 1, dy = shield.Height - 1;
            Move("Pack_5_3");
            yield return null;
            Require(p.Shield == null && p.Positions.Any(i => i.Id == shield.Id && i.Area == Storage.Pack &&
                i.X + shield.Width == 6 && i.Y + shield.Height == 4), "Shield missed expanded edge");
            ExecuteEvents.Execute(Point("Item_" + shield.Id), pointer, ExecuteEvents.pointerEnterHandler);
            yield return null;
            Require(GameObject.Find("GearPreview"), "Dock tooltip missing");
            Shot("04_dock_edge");
            Move($"Gear_{x+dx}_{y+dy}");
            yield return null;
            Require(p.Shield?.Id == shield.Id, "Shield not restored");
            var potion = EquipmentItem.HealingPotion();
            p.AddToPack(potion);
            var actor = Field<CombatController>("_combat").Player;
            int hp = p.Hp;
            actor.Hp = p.Hp = hp - 5;
            Call("BuildDiceButtons", false);
            yield return null;
            var bottle = Point("Item_" + potion.Id);
            ExecuteEvents.Execute(bottle, pointer, ExecuteEvents.pointerClickHandler);
            Require(p.Inventory.Contains(potion) && p.Hp == hp - 5, "Click consumed medicine");
            pointer.pointerDrag = bottle;
            ExecuteEvents.Execute(bottle, pointer, ExecuteEvents.beginDragHandler);
            ExecuteEvents.Execute(bottle, pointer, ExecuteEvents.endDragHandler);
            Require(p.Inventory.Contains(potion) && !GameObject.Find("MedicineTarget"), "Cancelled drag consumed medicine");
            ExecuteEvents.Execute(bottle, pointer, ExecuteEvents.beginDragHandler);
            yield return null;
            var recipient = Point("MedicineTarget");
            ExecuteEvents.Execute(bottle, pointer, ExecuteEvents.dragHandler);
            yield return null;
            Shot("04_medicine");
            ExecuteEvents.Execute(recipient, pointer, ExecuteEvents.dropHandler);
            ExecuteEvents.Execute(bottle, pointer, ExecuteEvents.endDragHandler);
            yield return null;
            Require(!p.Inventory.Contains(potion) && p.Hp == hp && actor.Hp == hp, "Medicine drop failed");
            p.WaistBag = waist;
            p.BackPack = pack;
            Call("BuildDiceButtons", false);
            yield return null;
            Debug.Log("DOCK PASS");
        }

        static IEnumerator FightBoss(PlayerProgress p, CombatController combat, int act)
        {
            string prefix = act == 1 ? "04" : $"act{act}";
            int cleared = p.NodesCleared;
            int seed = BattleSeed(p);
            bool needHit = CheckHit(act);
            if (needHit) Require(!combat.Player.HasActiveShield, "Shield still equipped");
            Debug.Log($"FIRST_AREA battle seed={seed}");
            for (int turn = 1; turn <= 30 && combat.Enemy.IsAlive && combat.Player.IsAlive; turn++)
            {
                Require(combat.Phase == CombatPhase.PlayerRoll, "Unexpected combat phase");
                if (turn == 2 || turn == 3) Shot(prefix + "_intent_" + turn);
                Call("ShowRoll");
                Random.InitState(seed + turn);
                GameObject.Find("Btn_擲骰子").GetComponent<Button>().onClick.Invoke();
                yield return new WaitForSecondsRealtime(2.1f);
                Keep(combat);
                Call("DrawRoll",false);
                if (combat.Dice.CanReroll)
                {
                    Random.InitState(seed + turn + 100);
                    GameObject.Find("Btn_重擲").GetComponent<Button>().onClick.Invoke();
                    yield return new WaitForSecondsRealtime(2.1f);
                }
                LockSkills(combat.Dice);
                Call("DrawRoll",false);
                yield return null;
                Shot(prefix + "_dice_" + turn);
                var target = BodyPart.Torso;
                Debug.Log($"FIRST_AREA turn={turn} intent={combat.Intent} target={target} dice={string.Join(",", combat.PendingActions)}");
                int before = combat.Player.Hp;
                int enemyBefore = combat.Enemy.Hp;
                Random.InitState(seed + turn + 200);
                GameObject.Find("Btn_依序執行").GetComponent<Button>().onClick.Invoke();
                if (GameObject.Find("Target_Torso") is GameObject torso) torso.GetComponent<Button>().onClick.Invoke();
                if (CheckHit(act) && combat.Exchanges.Count > 0 && combat.Exchanges[0].player &&
                    combat.Exchanges[0].label == "攻擊" && combat.Exchanges[0].damage > 0)
                {
                    while (Field<bool>("animating") && !GameObject.Find("Impact_攻擊")) yield return null;
                    Require(GameObject.Find("Impact_攻擊") && Field<Text>("_enemyHpText").text ==
                        $"{Mathf.Max(0, enemyBefore - combat.Exchanges[0].damage)}/{combat.Enemy.MaxHp}", "Attack contact HP mismatch");
                    yield return null;
                    Shot(prefix + "_strike_" + turn);
                    yield return new WaitForSecondsRealtime(.08f);
                }
                else yield return new WaitForSecondsRealtime(.31f);
                Canvas.ForceUpdateCanvases();
                var impact = UnityEngine.Object.FindObjectOfType<CombatFlare>();
                if (impact)
                {
                    var first = combat.Exchanges[0];
                    Require(Field<Text>("_playerBlockText").text == first.playerBlock.ToString() &&
                        Field<Text>("_enemyBlockText").text == first.enemyBlock.ToString(), "Stale block at first impact");
                    var mesh = impact.canvasRenderer.GetMesh();
                    Require(mesh && mesh.vertexCount > 0, "Empty impact mesh");
                }
                Shot(prefix + "_action_" + turn);
                if (needHit && combat.Player.Hp < before)
                {
                    while (Field<bool>("animating"))
                    {
                        var fx = UnityEngine.Object.FindObjectOfType<CombatFlare>();
                        if (fx && fx.BossAct == act && combat.Exchanges.Any(e =>
                            !e.player && e.damage > 0 && fx.name == "Impact_" + e.label))
                        {
                            yield return null;
                            Shot(prefix + "_boss_contact");
                            yield return new WaitForSecondsRealtime(.07f);
                            Canvas.ForceUpdateCanvases();
                            Require(fx && fx.canvasRenderer.GetMesh().vertexCount > 0, "Missing boss hit mesh");
                            Require(Field<Text>("_playerHpText").text == $"{combat.Player.Hp}/{combat.Player.MaxHp}" &&
                                Mathf.Approximately(Field<Image>("_playerHpFill").rectTransform.localScale.x,
                                    (float)combat.Player.Hp / combat.Player.MaxHp), "Stale HP at boss impact");
                            Shot(prefix + "_hit");
                            Debug.Log($"BOSS_HIT act={act} hp={before}->{combat.Player.Hp}");
                            needHit = false;
                            break;
                        }
                        yield return null;
                    }
                }
                else if (act > 1 && turn == 2 && !CheckHit(act))
                {
                    float lastGuard = -1;
                    int lastBlock = -1;
                    while (Field<bool>("animating") && !GameObject.Find("EnemyDiceTurn"))
                    {
                        if (GameObject.Find("Impact_舉盾"))
                        {
                            int block = int.Parse(Field<Text>("_playerBlockText").text);
                            if (block != lastBlock)
                            {
                                if (lastGuard >= 0)
                                {
                                    float gap = Time.unscaledTime - lastGuard;
                                    Debug.Log($"GUARD_STACK {lastBlock}->{block} gap={gap}");
                                    Shot(prefix + "_stack");
                                }
                                lastGuard = Time.unscaledTime;
                                lastBlock = block;
                            }
                        }
                        else if (UnityEngine.Object.FindObjectOfType<CombatFlare>()) lastGuard = -1;
                        yield return null;
                    }
                    while (Field<bool>("animating") && GameObject.Find("EnemyDiceTurn")) yield return null;
                    while (Field<bool>("animating") && !GameObject.Find("Impact_格擋")) yield return null;
                    if (GameObject.Find("Impact_格擋"))
                    {
                        yield return new WaitForSecondsRealtime(.09f);
                        var guard = combat.Exchanges.First(e => !e.player && e.label == "格擋");
                        Require(Field<Text>("_playerBlockText").text == guard.playerBlock.ToString(), "Stale block after guard");
                        Shot(prefix + "_guard");
                        if (combat.Exchanges.Any(e => e.player && e.label == "盾反" && e.damage > 0))
                        {
                            while (Field<bool>("animating") && !GameObject.Find("Impact_盾反")) yield return null;
                            Require(GameObject.Find("Impact_盾反"), "Missing counter impact");
                            Require(Field<Text>("_enemyHpText").text == $"{combat.Enemy.Hp}/{combat.Enemy.MaxHp}",
                                "Counter damage not displayed at contact");
                            yield return null;
                            Shot(prefix + "_counter_contact");
                            yield return new WaitForSecondsRealtime(.12f);
                            Shot(prefix + "_counter_recoil");
                        }
                    }
                }
                while (Field<bool>("animating")) yield return null;
                Debug.Log("FIRST_AREA actions="+string.Join(",",combat.Exchanges));
                Debug.Log($"FIRST_AREA hp={combat.Player.Hp} boss={combat.Enemy.Hp}");
            }
            Require(!needHit, $"No damaging boss impact captured in act {act}");
            yield return new WaitForSecondsRealtime(.85f);
            Require(!combat.Enemy.IsAlive && combat.Player.IsAlive && p.NodesCleared == cleared + 1 &&
                GameObject.Find("BattleRewards"), "Boss victory not awarded");
            Shot(act == 1 ? "05_victory" : prefix + "_victory");
        }

        static IEnumerator CaptureFerryIai()
        {
            game.TestShowStage("stage_01_ashwood_ferry",false,false,"bandit");
            var progress = Field<PlayerProgress>("_progress");
            progress.Weapon = EquipmentItem.WoodenBlade();
            var combat = Field<CombatController>("_combat");
            combat.SyncPlayerEquipment();
            Call("RefreshCombatView");
            yield return null;
            while (GameObject.Find("StageArrival")) yield return null;
            Shot("ferry_iai_ready");
            Call("ShowRoll");
            GameObject.Find("Btn_擲骰子").GetComponent<Button>().onClick.Invoke();
            yield return new WaitForSecondsRealtime(2.1f);
            for (int i = 0; i < 4; i++)
                combat.Dice.CurrentRoll[i] = combat.Dice.Side(i,i < 3 ? 1 : 0);
            LockSkills(combat.Dice);
            Call("DrawRoll",false);
            int before = combat.Enemy.Hp;
            GameObject.Find("Btn_依序執行").GetComponent<Button>().onClick.Invoke();
            if (GameObject.Find("Target_Torso") is GameObject torso) torso.GetComponent<Button>().onClick.Invoke();
            const string skill = "居合斬";
            int damage = combat.Exchanges.Where(e => e.player && e.label == skill).Sum(e => e.damage);
            Require(damage > 0, "Expected a damaging ferry iai strike");
            while (Field<bool>("animating") && !GameObject.Find("Impact_" + skill)) yield return null;
            var impact = GameObject.Find("Impact_" + skill);
            Canvas.ForceUpdateCanvases();
            Require(impact && impact.GetComponent<CombatFlare>().canvasRenderer.GetMesh().vertexCount > 0,
                "Missing ferry iai contact mesh");
            Require(Field<Text>("_enemyHpText").text ==
                $"{Mathf.Max(0,before-damage)}/{combat.Enemy.MaxHp}", "Iai damage not displayed at contact");
            Shot("ferry_iai_contact");
            Require(!GameObject.Find("EnemyDiceTurn"), "Enemy dice shown before player exchanges finished");
            yield return new WaitForSecondsRealtime(.13f);
            Require(impact && !GameObject.Find("EnemyDiceTurn") &&
                Field<Text>("_enemyHpText").text == $"{Mathf.Max(0,before-damage)}/{combat.Enemy.MaxHp}",
                "Iai recovery interrupted or reapplied damage");
            Shot("ferry_iai_recovery");
            while (Field<bool>("animating") && !GameObject.Find("EnemyDiceTurn")) yield return null;
            var enemyTurn = GameObject.Find("EnemyDiceTurn");
            Require(enemyTurn && combat.EnemyInitialRoll?.Length == 3, "Missing regular enemy dice turn");
            var enemyDice = combat.EnemyDice;
            Require(enemyDice.RerollUsed == (enemyDice.Locked.Count < 3) &&
                enemyDice.Locked.All(i => enemyDice.CurrentRoll[i] == combat.EnemyInitialRoll[i]),
                "Enemy reroll changed a locked die or skipped an unlocked die");
            var enemyLabel = enemyTurn.GetComponent<Text>();
            string ExpectedFaces(System.Collections.Generic.IEnumerable<DieFace> faces) =>
                string.Join("　",faces.Select((face,i) => DiceRoller.FaceNameZh(face) +
                    (enemyDice.Locked.Contains(i) ? "（鎖定）" : "")));
            while (enemyLabel && enemyLabel.text == "敵方回合 · 擲骰") yield return null;
            Require(enemyLabel && enemyLabel.text == "敵方擲骰 · " + ExpectedFaces(combat.EnemyInitialRoll),
                "Enemy roll banner does not match the dice and locks");
            Shot("ferry_enemy_roll");
            if (enemyDice.RerollUsed)
            {
                while (enemyLabel && enemyLabel.text.StartsWith("敵方擲骰 · ")) yield return null;
                Require(enemyLabel && enemyLabel.text == "敵方重擲 · " + ExpectedFaces(enemyDice.CurrentRoll),
                    "Enemy reroll banner does not match the dice and locks");
                Shot("ferry_enemy_reroll");
            }
            Require(combat.EnemyTurnStart < combat.Exchanges.Count, "Missing enemy dice settlement");
            var firstEnemyAction = combat.Exchanges[combat.EnemyTurnStart];
            Require(!firstEnemyAction.player, "Enemy dice did not lead into an enemy action");
            while (enemyTurn && Field<bool>("animating")) yield return null;
            string enemyImpactName = "Impact_" + firstEnemyAction.label;
            while (Field<bool>("animating") && !GameObject.Find(enemyImpactName)) yield return null;
            Require(GameObject.Find(enemyImpactName) &&
                Field<Text>("_playerBlockText").text == firstEnemyAction.playerBlock.ToString() &&
                Field<Text>("_enemyBlockText").text == firstEnemyAction.enemyBlock.ToString(),
                "Block HUD did not update at the first enemy dice action");
            Shot("ferry_enemy_settlement");
            var blocked = combat.Exchanges.Skip(combat.EnemyTurnStart)
                .FirstOrDefault(e => !e.player && e.label == "格擋");
            Require(blocked.label != null && blocked.playerBlock < firstEnemyAction.playerBlock,
                "Expected an enemy attack to consume player block");
            while (Field<bool>("animating") && !GameObject.Find("Impact_格擋")) yield return null;
            Require(GameObject.Find("Impact_格擋") &&
                Field<Text>("_playerBlockText").text == blocked.playerBlock.ToString() &&
                Field<Text>("_playerHpText").text == $"{combat.Player.MaxHp}/{combat.Player.MaxHp}",
                "Blocked enemy hit did not update guard without damaging HP");
            Shot("ferry_enemy_blocked");
            while (Field<bool>("animating")) yield return null;
            Require(combat.Phase == CombatPhase.PlayerRoll && combat.Round == 2 &&
                !GameObject.Find("EnemyDiceTurn"), "Enemy turn did not return control to the player");
        }

        static IEnumerator CaptureStages()
        {
            var keys = (string[])typeof(GameBootstrap).GetField("StageNames", BindingFlags.Static | BindingFlags.NonPublic).GetValue(null);
            foreach (string key in keys)
            {
                bool boss = key.EndsWith("war_camp") || key.EndsWith("castle_ramparts") || key.EndsWith("throne_hall");
                game.TestShowStage(key,false,boss,boss ? "boss" : "bandit");
                yield return null;
                while (GameObject.Find("StageArrival")) yield return null;
                yield return new WaitForSecondsRealtime(.35f);
                Shot(key);
            }
        }
    }
}
