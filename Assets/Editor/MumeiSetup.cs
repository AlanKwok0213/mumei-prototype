using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;
using UnityEngine.UI;
using UnityEngine.EventSystems;
using System.Linq;

namespace Mumei.EditorTools
{
    public static class MumeiSetup
    {
        public static void SmokeTest()
        {
            if (!Application.isBatchMode) throw new System.InvalidOperationException("Batch mode only");
            EditorSceneManager.OpenScene("Assets/Scenes/Bootstrap.unity");
            SessionState.SetBool("Mumei.Smoke", true);
            EditorApplication.EnterPlaymode();
        }

        [InitializeOnLoadMethod]
        static void ResumeSmokeTest()
        {
            if (!SessionState.GetBool("Mumei.Smoke", false)) return;
            EditorApplication.update += CheckScene;
        }

        static void CheckScene()
        {
            if (!EditorApplication.isPlaying || Time.frameCount < 5) return;
            EditorApplication.update -= CheckScene;
            SessionState.EraseBool("Mumei.Smoke");
            try
            {
                if (!GameBootstrap.Instance || Object.FindObjectsOfType<UnityEngine.UI.Button>().Length < 4)
                    throw new System.Exception("Bootstrap title did not initialize");
                var player = new PlayerProgress { Weapon = EquipmentItem.WoodenBlade(), MissingLimbs = 1 << (int)BodyPart.RightArm, Turns = 8 };
                var saved = JsonUtility.FromJson<PlayerProgress>(JsonUtility.ToJson(player));
                var combat = new CombatController();
                combat.StartCombat(saved, false, false, _ => null);
                if (!combat.Player.Missing(BodyPart.RightArm) || saved.DiceCount != 3 || saved.Turns != 8)
                    throw new System.Exception("Injury checkpoint failed");
                saved.MissingLimbs = 0;
                if (saved.DiceCount != 4) throw new System.Exception("Weapon die not restored");
                saved.Equip(EquipmentItem.Trade(false));
                saved.Inventory.Add(EquipmentItem.BanditBlade());
                saved.ArrangeInventory();
                if (saved.MoveItem("bandit_blade",Storage.Gear,0,0) ||
                    saved.MoveItem("bandit_blade",Storage.Gear,2,3) ||
                    !saved.MoveItem("bandit_blade",Storage.Gear,2,2))
                    throw new System.Exception("Inventory collision, bounds or role limit failed");
                saved = JsonUtility.FromJson<PlayerProgress>(JsonUtility.ToJson(saved));
                saved.ArrangeInventory();
                combat.StartCombat(saved,false,false,_ => null);
                combat.BeginPlayerRoll();
                if (!saved.Positions.Exists(p => p.Id == "bandit_blade" && p.X == 2 && p.Y == 2) ||
                    combat.PendingActions.Count != 6 || combat.Dice.WeaponFaces.Count != 2 ||
                    !saved.MoveItem("warden",Storage.Pack,2,2) ||
                    !saved.HasSecondWeapon || saved.DiceCount != 5)
                    throw new System.Exception("Inventory reload or dual weapon dice failed");
                var island = new MapGenerator();
                island.GenerateIsland();
                var visitor = new PlayerProgress { Credit = 10 };
                island.Hero = island.Nodes[island.StartId].NextIds[0];
                island.Advance(visitor, island.StartId);
                if (island.Hero != island.StartId) throw new System.Exception("Hero pursuit failed");
                island.Revive = 3;
                island.Advance(visitor, island.StartId);
                island.Advance(visitor, island.StartId);
                if (island.Revive != 1) throw new System.Exception("Premature revival");
                island.Advance(visitor, island.StartId);
                if (island.Revive != 0 || island.Hero != island.StartId) throw new System.Exception("Revival failed");
                while (island.Day < 7) island.Advance(visitor, island.StartId);
                if (island.Hunter >= 0) throw new System.Exception("Early boss");
                island.Advance(visitor, island.StartId);
                if (island.Hunter < 0) throw new System.Exception("Missing boss");
                if (island.InSight(island.StartId,island.Hunter)) throw new System.Exception("Boss spawned in sight");
                var distances = island.StepsTo(island.StartId);
                int before = distances[island.Hunter];
                if (distances.Any(d=>d<0)) throw new System.Exception("Disconnected map");
                island.Advance(visitor,island.StartId);
                if (distances[island.Hunter] != before-1) throw new System.Exception("Boss pursuit failed");
                Debug.Log("Mumei Play Mode smoke passed");
                GameBootstrap.Instance.StartCoroutine(RunCampaign());
            }
            catch (System.Exception error)
            {
                Debug.LogException(error);
                EditorApplication.Exit(1);
            }

            static System.Collections.IEnumerator RunCampaign()
            {
                Random.InitState(2412);
                Time.timeScale = 12;
                PlayerPrefs.DeleteKey("mumei.test.1");
                bool failed = false;
                Application.logMessageReceived += (_, trace, type) =>
                {
                    if (type == LogType.Exception || type == LogType.Error) failed = true;
                };
                bool naturalRun = System.Environment.GetEnvironmentVariable("MUMEI_NATURAL_RUN") == "1";
                bool equipped = naturalRun, reloaded = false, jobVerified = false;
                int islands = 0;
                Sprite heldFace = null;
                bool rerolled = false;
                int routeGoal = -1;
                bool travelled = naturalRun;
                float deadline = Time.realtimeSinceStartup + 300;
                while (Time.realtimeSinceStartup < deadline && !failed)
                {
                    yield return null;
                    if (GameObject.Find("PageCurtain")) continue;
                    var buttons = Object.FindObjectsOfType<Button>().Where(b => b.IsInteractable()).ToArray();
                    Button Find(string prefix) => buttons.FirstOrDefault(b => b.name.StartsWith("Btn_" + prefix));
                    if (GameObject.Find("NodeResult") && Find("繼續")) { Find("繼續").onClick.Invoke(); continue; }
                    var forward = buttons.FirstOrDefault(b => b.name == "BackstoryNext" || b.name == "PrisonUnlock");
                    if (forward) { forward.onClick.Invoke(); continue; }
                    var choices = buttons.Where(b => b.transform.parent.name.StartsWith("QCol_"))
                        .OrderBy(b => b.transform.GetSiblingIndex()).ToArray();
                    var answer = choices.FirstOrDefault();
                    if (naturalRun && answer && answer.transform.parent.name == "QCol_入獄前身份")
                        answer = choices[2];
                    if (answer) { answer.onClick.Invoke(); continue; }
                    if (GameObject.FindObjectsOfType<Text>().Any(t => t.text == "銘兵歸還") && islands == 3 && jobVerified)
                    {
                        Debug.Log(naturalRun ? "Campaign passed: natural medic run, reload, three islands, victory"
                            : "Campaign passed: title, creation, job drag, reload, three islands, victory");
                        PlayerPrefs.DeleteKey("mumei.test.1");
                        EditorApplication.Exit(0);
                        yield break;
                    }
                    if (buttons.Length == 0) continue;
                    if (buttons.Any(b => b.name == "RollHit"))
                    {
                        buttons.First(b => b.name == "RollHit").onClick.Invoke();
                        continue;
                    }
                    if (Find("擲骰子"))
                    {
                        Find("擲骰子").onClick.Invoke();
                        if (!jobVerified && reloaded)
                        {
                            if (GameBootstrap.Instance.Progress.Job?.Id != "medic" || GameBootstrap.Instance.Combat.PendingActions.Count != GameBootstrap.Instance.Progress.DiceCount)
                                throw new System.Exception("Missing profession die after reload");
                            jobVerified = true;
                        }
                        continue;
                    }
                    if (GameObject.Find("DicePanel") && !Find("依序執行")) continue;
                    var target = buttons.FirstOrDefault(b => b.name == "Target_Torso");
                    if (target) { target.onClick.Invoke(); continue; }
                    if (!rerolled && Find("重擲"))
                    {
                        var die = buttons.First(b => b.name == "Die_0");
                        if (!heldFace)
                        {
                            heldFace = die.image.sprite;
                            if (!heldFace) throw new System.Exception("Missing die face");
                            die.onClick.Invoke();
                        }
                        else
                        {
                            if (!die.transform.Find("lock")) throw new System.Exception("Missing lock badge");
                            Find("重擲").onClick.Invoke();
                            rerolled = true;
                        }
                        continue;
                    }
                    if (rerolled && heldFace && Find("依序執行"))
                    {
                        var die = buttons.First(b => b.name == "Die_0");
                        if (die.image.sprite != heldFace || !die.transform.Find("lock") || Find("重擲"))
                            throw new System.Exception("Locked die or reroll limit changed after animation");
                        heldFace = null;
                    }
                    if (System.Environment.GetEnvironmentVariable("MUMEI_PREVIEW") == "1")
                    {
                        if (Find("卷宗 1")) Capture("Slots");
                        if (Find("擲骰 ×")) Capture("Battle" + islands);
                        if (Find("收起行囊")) Capture("Wardrobe");
                        if (Find("行囊")) Capture("Map" + islands);
                        if (Find("依序執行")) Capture("Dice");
                    }
                    var menu = buttons.FirstOrDefault(b => b.name == (reloaded ? "TitleBtn_1" : "TitleBtn_0"));
                    if (menu) { menu.onClick.Invoke(); continue; }
                    if (!equipped && Find("收起行囊"))
                    {
                        var data = new PointerEventData(EventSystem.current);
                        var src = GameObject.Find("Item_medic");
                        data.position = RectTransformUtility.WorldToScreenPoint(null,src.transform.position) + new Vector2(-5,5);
                        ExecuteEvents.Execute(src,data,ExecuteEvents.beginDragHandler);
                        var dst = GameObject.Find("Gear_1_3");
                        data.position = RectTransformUtility.WorldToScreenPoint(null,dst.transform.position);
                        ExecuteEvents.Execute(src,data,ExecuteEvents.dragHandler);
                        ExecuteEvents.Execute(dst,data,ExecuteEvents.dropHandler);
                        ExecuteEvents.Execute(src,data,ExecuteEvents.endDragHandler);
                        equipped = true;
                        yield return null;
                        GameObject.Find("Btn_收起行囊").GetComponent<Button>().onClick.Invoke();
                        continue;
                    }
                    if (Find("行囊"))
                    {
                        if (!equipped)
                        {
                            GameBootstrap.Instance.Progress.AddToPack(EquipmentItem.Trade(true));
                            Find("行囊").onClick.Invoke();
                            continue;
                        }
                        if (!reloaded)
                        {
                            reloaded = true;
                            Find("設定").onClick.Invoke();
                            yield return new WaitForSecondsRealtime(.75f);
                            GameObject.Find("Btn_載入遊戲").GetComponent<Button>().onClick.Invoke();
                            if (naturalRun) continue;
                            var fixture = JsonUtility.FromJson<GameBootstrap.Checkpoint>(PlayerPrefs.GetString("mumei.test.1"));
                            var distances = fixture.map.StepsTo(fixture.node);
                            routeGoal = fixture.map.Nodes.First(n => distances[n.Id] == 2).Id;
                            foreach (int id in fixture.map.Nodes[fixture.node].NextIds)
                                if (fixture.map.Nodes[id].NextIds.Contains(routeGoal)) fixture.map.Nodes[id].Cleared = true;
                            fixture.map.Nodes[routeGoal].Cleared = true;
                            PlayerPrefs.SetString("mumei.test.1",JsonUtility.ToJson(fixture));
                            continue;
                        }
                        islands = JsonUtility.FromJson<GameBootstrap.Checkpoint>(PlayerPrefs.GetString("mumei.test.1")).player.CurrentAct;
                        if (!travelled)
                        {
                            var checkpoint = JsonUtility.FromJson<GameBootstrap.Checkpoint>(PlayerPrefs.GetString("mumei.test.1"));
                            if (checkpoint.map.Day == 0)
                            {
                                GameObject.Find("MapScale").GetComponent<Button>().onClick.Invoke();
                                yield return null;
                                if (System.Environment.GetEnvironmentVariable("MUMEI_PREVIEW") == "1") Capture("Overview");
                                GameObject.Find("Destination_"+routeGoal).GetComponent<Button>().onClick.Invoke();
                                continue;
                            }
                            if (checkpoint.node != routeGoal || checkpoint.map.Day != 2 || checkpoint.player.Turns != 2)
                                throw new System.Exception("Automatic route did not advance one turn per stop");
                            travelled = true;
                            GameObject.Find("MapScale").GetComponent<Button>().onClick.Invoke();
                            continue;
                        }
                        var nodes = buttons.Where(b => b.transform.parent.name == "MapScenery").ToList();
                        var next = Find("魔王") ?? Find("世界頭目") ?? Find("殘跡") ?? Find("篝火") ?? Find("·") ?? nodes.FirstOrDefault();
                        if (next) { next.onClick.Invoke(); continue; }
                    }
                    string[] actions = { "卷宗 1", "下一步", "出發", "離開", "擲行動骰", "繼續", "迎戰", "依序執行", "讀取戰前" };
                    var action = actions.Select(Find).FirstOrDefault(b => b != null);
                    if (action) { action.onClick.Invoke(); continue; }
                    Debug.LogError("Unexpected UI: " + string.Join(",",buttons.Select(b => b.name)));
                    break;
                }
                Debug.LogError("Campaign failed at island " + islands);
                EditorApplication.Exit(1);
            }
        }

        static void Capture(string name)
        {
            string path = "Library/" + name + ".png";
            if (System.IO.File.Exists(path)) return;
            var camera = Camera.main;
            var canvas = Object.FindObjectOfType<Canvas>();
            var target = RenderTexture.GetTemporary(1920,1080,24);
            var previous = RenderTexture.active;
            var pixels = new Texture2D(1920,1080,TextureFormat.RGB24,false);
            try
            {
                camera.targetTexture = target;
                canvas.renderMode = RenderMode.ScreenSpaceCamera;
                canvas.worldCamera = camera;
                Canvas.ForceUpdateCanvases();
                camera.Render();
                RenderTexture.active = target;
                pixels.ReadPixels(new Rect(0,0,1920,1080),0,0);
                System.IO.File.WriteAllBytes(path,pixels.EncodeToPNG());
            }
            finally
            {
                canvas.renderMode = RenderMode.ScreenSpaceOverlay;
                canvas.worldCamera = null;
                camera.targetTexture = null;
                RenderTexture.active = previous;
                RenderTexture.ReleaseTemporary(target);
                Object.Destroy(pixels);
            }
        }

        [MenuItem("無銘之途/建立 Bootstrap 場景並加入 Build")]
        public static void CreateBootstrapScene()
        {
            var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            var go = new GameObject("GameBootstrap");
            go.AddComponent<GameBootstrap>();
            System.IO.Directory.CreateDirectory("Assets/Scenes");
            EditorSceneManager.SaveScene(scene, "Assets/Scenes/Bootstrap.unity");

            var scenes = new EditorBuildSettingsScene[]
            {
                new EditorBuildSettingsScene("Assets/Scenes/Bootstrap.unity", true)
            };
            EditorBuildSettings.scenes = scenes;

            // Ensure Resources textures import as sprites
            ForceSpriteImport("Assets/Resources/Sprites");
            AssetDatabase.Refresh();
            EditorUtility.DisplayDialog("無銘之途", "Bootstrap 場景已建立。按 Play 即可玩原型。", "好");
        }

        [MenuItem("無銘之途/強制 Sprites 匯入設定")]
        public static void ForceSpritesMenu()
        {
            ForceSpriteImport("Assets/Resources/Sprites");
            ForceSpriteImport("Assets/Art");
            AssetDatabase.Refresh();
            EditorUtility.DisplayDialog("無銘之途", "已將貼圖設為 Sprite (2D)。", "好");
        }

        public static void CaptureUocharSeveredOnly()
        {
            if (!Application.isBatchMode) throw new System.InvalidOperationException("Batch mode only");
            ForceSpriteImport("Assets/Resources/Sprites/PaperDoll");
            AssetDatabase.Refresh();
            EditorSceneManager.OpenScene("Assets/Scenes/Bootstrap.unity");
            SessionState.SetBool("Mumei.CaptureSeveredOnly", true);
            EditorApplication.EnterPlaymode();
        }

        [InitializeOnLoadMethod]
        static void ResumeCaptureSeveredOnly()
        {
            if (!SessionState.GetBool("Mumei.CaptureSeveredOnly", false)) return;
            EditorApplication.update += RunCaptureSeveredOnly;
        }

        static void RunCaptureSeveredOnly()
        {
            if (!EditorApplication.isPlaying || Time.frameCount < 5) return;
            EditorApplication.update -= RunCaptureSeveredOnly;
            SessionState.EraseBool("Mumei.CaptureSeveredOnly");
            GameBootstrap.Instance.StartCoroutine(CaptureSeveredOnlyScreens());
        }

        static System.Collections.IEnumerator CaptureSeveredOnlyScreens()
        {
            string outDir = "/workspace/mumei-paperdoll-preview/smoke";
            System.IO.Directory.CreateDirectory(outDir);
            var canvas = Object.FindObjectOfType<Canvas>();
            var cam = Camera.main;
            if (canvas != null && cam != null)
            {
                canvas.renderMode = RenderMode.ScreenSpaceCamera;
                canvas.worldCamera = cam;
                canvas.planeDistance = 10f;
            }
            System.Collections.IEnumerator Snap(string filename)
            {
                yield return null; yield return null;
                Canvas.ForceUpdateCanvases();
                if (cam == null) yield break;
                var rt = new RenderTexture(1920, 1080, 24);
                var prev = cam.targetTexture;
                cam.targetTexture = rt; cam.Render(); RenderTexture.active = rt;
                var tex = new Texture2D(1920, 1080, TextureFormat.RGB24, false);
                tex.ReadPixels(new Rect(0, 0, 1920, 1080), 0, 0); tex.Apply();
                cam.targetTexture = prev; RenderTexture.active = null; Object.Destroy(rt);
                System.IO.File.WriteAllBytes(System.IO.Path.Combine(outDir, filename), tex.EncodeToPNG());
                Object.Destroy(tex);
                Debug.Log("Captured: " + filename);
            }
            var gb = GameBootstrap.Instance;
            gb.TestStartBattleBare();
            yield return Snap("uochar_04_battle_bare_prisoner.png");
            gb.TestDemoSeverAndStrip();
            yield return Snap("uochar_06_battle_severed_stripped.png");
            Debug.Log("Mumei severed-only capture COMPLETE!");
            EditorApplication.Exit(0);
        }

        public static void VerifyV5AndCapture()
        {
            if (!Application.isBatchMode) throw new System.InvalidOperationException("Batch mode only");
            ForceSpriteImport("Assets/Resources/Sprites/PaperDoll");
            ForceSpriteImport("Assets/Resources/Sprites/UI");
            ForceSpriteImport("Assets/Resources/Sprites");
            AssetDatabase.Refresh();
            EditorSceneManager.OpenScene("Assets/Scenes/Bootstrap.unity");
            SessionState.SetBool("Mumei.VerifyV5", true);
            EditorApplication.EnterPlaymode();
        }

        [InitializeOnLoadMethod]
        static void ResumeVerifyV5()
        {
            if (!SessionState.GetBool("Mumei.VerifyV5", false)) return;
            EditorApplication.update += RunVerifyV5;
        }

        static void RunVerifyV5()
        {
            if (!EditorApplication.isPlaying || Time.frameCount < 5) return;
            EditorApplication.update -= RunVerifyV5;
            SessionState.EraseBool("Mumei.VerifyV5");
            try
            {
                // 1. Run core + v5 unit assertions
                if (!GameBootstrap.Instance) throw new System.Exception("GameBootstrap did not initialize");
                var lib = HumanoidPaperDollRig.SharedLibrary;
                if (lib == null || lib.GetSprite("Base", "base_Torso") == null || lib.GetSprite("Weapon", "wpn_wooden_blade") == null)
                    throw new System.Exception("SpriteLibraryAsset failed to load PaperDoll sprites");

                // Unarmed fist fallback checks
                var p = new PlayerProgress { Weapon = EquipmentItem.Fist(), MissingLimbs = 0 };
                if (!p.IsUnarmed || !p.CanUseFist) throw new System.Exception("Unarmed fist check failed");
                p.MissingLimbs = 1 << (int)BodyPart.RightArm;
                if (!p.CanUseFist) throw new System.Exception("Single intact arm should still allow fist");
                p.MissingLimbs = (1 << (int)BodyPart.RightArm) | (1 << (int)BodyPart.LeftArm);
                if (p.CanUseFist) throw new System.Exception("Both arms severed should disable fist");

                // Enemy part-targeted gear strip + loot pool checks
                var c = new CombatController();
                p.MissingLimbs = 0;
                c.StartCombat(p, false, false, _ => null);
                var strippedWpn = c.TryStripEnemyGear(c.Enemy, BodyPart.RightArm, true);
                if (strippedWpn == null || c.Enemy.HasActiveWeapon || c.LootPool.Count != 1)
                    throw new System.Exception("Enemy weapon strip / loot pool failed");

                // Chest combined loot pool & consumable use checks
                p.Hp = 15;
                p.MissingLimbs = 1 << (int)BodyPart.LeftArm;
                p.AddToPack(EquipmentItem.RegenPotion());
                if (!p.UseConsumable("regen_potion") || p.MissingLimbs != 0 || p.Hp != 21)
                    throw new System.Exception("RegenPotion consumable check failed");

                // Original inventory bounds/collision checks
                var invTest = new PlayerProgress { Weapon = EquipmentItem.WoodenBlade() };
                invTest.Equip(EquipmentItem.Trade(false));
                invTest.Inventory.Add(EquipmentItem.LongBlade());
                invTest.ArrangeInventory();
                if (invTest.MoveItem("long_blade", Storage.Gear, 0, 0) ||
                    invTest.MoveItem("long_blade", Storage.Gear, 4, 2) ||
                    invTest.MoveItem("long_blade", Storage.Gear, 2, 0) ||
                    !invTest.MoveItem("wooden_blade", Storage.Pack, 4, 0) ||
                    !invTest.MoveItem("long_blade", Storage.Gear, 2, 0))
                    throw new System.Exception("Inventory collision/bounds check failed");

                Debug.Log("Mumei v5 unit assertions ALL PASSED!");
                GameBootstrap.Instance.StartCoroutine(CaptureV5Screens());
            }
            catch (System.Exception ex)
            {
                Debug.LogException(ex);
                EditorApplication.Exit(1);
            }
        }

        static System.Collections.IEnumerator CaptureV5Screens()
        {
            string outDir = "/workspace/mumei-paperdoll-preview/smoke";
            System.IO.Directory.CreateDirectory(outDir);
            var canvas = Object.FindObjectOfType<Canvas>();
            var cam = Camera.main;
            if (canvas != null && cam != null)
            {
                canvas.renderMode = RenderMode.ScreenSpaceCamera;
                canvas.worldCamera = cam;
                canvas.planeDistance = 10f;
            }

            System.Collections.IEnumerator Snap(string filename)
            {
                yield return null;
                yield return null;
                Canvas.ForceUpdateCanvases();
                if (cam != null)
                {
                    var rt = new RenderTexture(1920, 1080, 24);
                    var prev = cam.targetTexture;
                    cam.targetTexture = rt;
                    cam.Render();
                    RenderTexture.active = rt;
                    var tex = new Texture2D(1920, 1080, TextureFormat.RGB24, false);
                    tex.ReadPixels(new Rect(0, 0, 1920, 1080), 0, 0);
                    tex.Apply();
                    cam.targetTexture = prev;
                    RenderTexture.active = null;
                    Object.Destroy(rt);
                    System.IO.File.WriteAllBytes(System.IO.Path.Combine(outDir, filename), tex.EncodeToPNG());
                    Object.Destroy(tex);
                    Debug.Log("Captured: " + filename);
                }
            }

            var gb = GameBootstrap.Instance;
            gb.TestOpenCreation(1);
            yield return Snap("uochar_01_create_step1_head.png");
            gb.TestOpenCreation(2);
            yield return Snap("uochar_02_create_step2_backstory.png");
            gb.TestOpenCreation(3);
            yield return Snap("uochar_03_create_step3_banner.png");
            gb.TestStartBattleBare();
            yield return Snap("uochar_04_battle_bare_prisoner.png");
            gb.TestOpenBattleBagEquipped();
            yield return Snap("uochar_05_battle_bag_overlay.png");
            gb.TestDemoSeverAndStrip();
            yield return Snap("uochar_06_battle_severed_stripped.png");

            gb.TestShowStage("stage_02_coldbell_keep", false, false, "bandit");
            yield return Snap("uochar_07_stage_coldbell_keep.png");
            gb.TestShowStage("stage_03_molten_court", false, false, "sentinel");
            yield return Snap("uochar_08_stage_molten_court_sentinel.png");
            gb.TestShowStage("stage_05_sewer", false, true, "boss");
            yield return Snap("uochar_09_stage_sewer_boss.png");
            gb.TestShowStage("stage_06_ruined_chapel", false, false, "merchant");
            yield return Snap("uochar_10_stage_ruined_chapel_merchant.png");

            gb.TestCreationLook(3, 2, 2, 1);
            yield return Snap("uochar_11_create_step1_hair_beard_skin_scar.png");
            gb.TestOutfitPartial("tunic");
            yield return Snap("uochar_12_battle_tunic_only.png");
            gb.TestOutfitPartial("weapon");
            yield return Snap("uochar_13_battle_weapon_only.png");
            gb.TestOutfitPartial("shield");
            yield return Snap("uochar_14_battle_shield_only.png");

            gb.TestShowStage("stage_08_plains_road", false, false, "bandit");
            yield return Snap("uochar_15_stage_plains_road.png");
            gb.TestShowStage("stage_12_throne_hall", false, false, "sentinel");
            yield return Snap("uochar_16_stage_throne_hall.png");
            gb.TestShowStage("stage_15_war_camp", false, true, "boss");
            yield return Snap("uochar_17_stage_war_camp.png");
            gb.TestShowStage("stage_07_harbor_dock", false, false, "bandit");
            yield return Snap("uochar_18_stage_harbor_dock.png");

            Debug.Log("Mumei UO-character smoke screenshots COMPLETE!");
            EditorApplication.Exit(0);
        }

        static void ForceSpriteImport(string folder)
        {
            if (!System.IO.Directory.Exists(folder)) return;
            var guids = AssetDatabase.FindAssets("t:Texture2D", new[] { folder });
            foreach (var g in guids)
            {
                var path = AssetDatabase.GUIDToAssetPath(g);
                var importer = AssetImporter.GetAtPath(path) as TextureImporter;
                if (importer == null) continue;
                importer.textureType = TextureImporterType.Sprite;
                importer.spriteImportMode = SpriteImportMode.Single;
                importer.mipmapEnabled = false;
                importer.filterMode = FilterMode.Bilinear;
                string fn = System.IO.Path.GetFileNameWithoutExtension(path);
                if (fn == "ui_panel_slate") importer.spriteBorder = new Vector4(150, 120, 150, 120);
                else if (fn == "ui_panel_leather") importer.spriteBorder = new Vector4(150, 120, 150, 120);
                else if (fn.StartsWith("ui_btn_")) importer.spriteBorder = new Vector4(70, 28, 70, 28);
                else if (fn == "ui_hp_frame_ornate") importer.spriteBorder = new Vector4(44, 12, 44, 12);
                importer.SaveAndReimport();
            }
        }
    }
}
