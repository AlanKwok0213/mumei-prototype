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
                var player = new PlayerProgress { MissingLimbs = 1 << (int)BodyPart.RightArm, Turns = 8 };
                var saved = JsonUtility.FromJson<PlayerProgress>(JsonUtility.ToJson(player));
                var combat = new CombatController();
                combat.StartCombat(saved, false, false, _ => null);
                if (!combat.Player.Missing(BodyPart.RightArm) || saved.DiceCount != 3 || saved.Turns != 8)
                    throw new System.Exception("Injury checkpoint failed");
                saved.MissingLimbs = 0;
                if (saved.DiceCount != 4) throw new System.Exception("Weapon die not restored");
                saved.Equip(EquipmentItem.Trade(false));
                saved.Inventory.Add(EquipmentItem.LongBlade());
                saved.ArrangeInventory();
                if (saved.MoveItem("long_blade",Storage.Gear,0,0) ||
                    saved.MoveItem("long_blade",Storage.Gear,4,2) ||
                    !saved.MoveItem("long_blade",Storage.Gear,2,3) ||
                    saved.MoveItem("warden",Storage.Pack,2,2))
                    throw new System.Exception("Inventory collision, bounds or role limit failed");
                saved = JsonUtility.FromJson<PlayerProgress>(JsonUtility.ToJson(saved));
                saved.ArrangeInventory();
                combat.StartCombat(saved,false,false,_ => null);
                combat.BeginPlayerRoll();
                if (!saved.Positions.Exists(p => p.Id == "long_blade" && p.X == 2 && p.Y == 3) ||
                    combat.PendingActions.Count != 6 || combat.Dice.WeaponFaces.Count != 2 ||
                    !saved.MoveItem("long_blade",Storage.Pack,1,4) ||
                    !saved.MoveItem("warden",Storage.Pack,2,2) ||
                    saved.MoveItem("long_blade",Storage.Gear,2,3))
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
                bool equipped = false, reloaded = false, jobVerified = false;
                int islands = 0;
                Sprite heldFace = null;
                bool rerolled = false;
                int routeGoal = -1;
                bool travelled = false;
                for (int step = 0; step < 1800 && !failed; step++)
                {
                    yield return null;
                    var buttons = Object.FindObjectsOfType<Button>().Where(b => b.IsInteractable()).ToArray();
                    Button Find(string prefix) => buttons.FirstOrDefault(b => b.name.StartsWith("Btn_" + prefix));
                    if (GameObject.FindObjectsOfType<Text>().Any(t => t.text == "銘兵歸還") && islands == 3 && jobVerified)
                    {
                        Debug.Log("Campaign passed: title, creation, job drag, reload, three islands, victory");
                        PlayerPrefs.DeleteKey("mumei.test.1");
                        EditorApplication.Exit(0);
                        yield break;
                    }
                    if (buttons.Length == 0) continue;
                    if (reloaded && Find("擲骰 × 5"))
                    {
                        if (!GameObject.Find("Player/worn_medic") || !GameObject.Find("Player/worn_medic").GetComponent<Image>().sprite)
                            throw new System.Exception("Equipped profession missing from battle");
                        jobVerified = true;
                    }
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
                        if (Find("返回地圖")) Capture("Wardrobe");
                        if (Find("行囊")) Capture("Map" + islands);
                        if (Find("兩劍連擊")) Capture("Dice");
                    }
                    var menu = buttons.FirstOrDefault(b => b.name == "Btn_" && b.image.color.a == 0 &&
                        Mathf.Approximately(b.image.rectTransform.anchoredPosition.y, equipped ? -22 : 56));
                    if (menu) { menu.onClick.Invoke(); continue; }
                    if (Find("返回地圖"))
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
                        GameObject.Find("Btn_返回地圖").GetComponent<Button>().onClick.Invoke();
                        continue;
                    }
                    if (Find("行囊"))
                    {
                        if (!equipped) { Find("行囊").onClick.Invoke(); continue; }
                        if (!reloaded)
                        {
                            reloaded = true;
                            Find("第 ").onClick.Invoke();
                            var fixture = JsonUtility.FromJson<GameBootstrap.Checkpoint>(PlayerPrefs.GetString("mumei.test.1"));
                            var distances = fixture.map.StepsTo(fixture.node);
                            routeGoal = fixture.map.Nodes.First(n => distances[n.Id] == 2).Id;
                            foreach (int id in fixture.map.Nodes[fixture.node].NextIds)
                                if (fixture.map.Nodes[id].NextIds.Contains(routeGoal)) fixture.map.Nodes[id].Cleared = true;
                            fixture.map.Nodes[routeGoal].Cleared = true;
                            PlayerPrefs.SetString("mumei.test.1",JsonUtility.ToJson(fixture));
                            continue;
                        }
                        if (Find($"第 {islands+1} 區")) islands++;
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
                        var nodes = buttons.Where(b => b.name.StartsWith("Btn_") && b.name != "Btn_行囊" && !b.name.StartsWith("Btn_第 ")).ToList();
                        var next = Find("魔王") ?? Find("世界頭目") ?? Find("殘跡") ?? Find("篝火") ?? Find("·") ?? nodes.FirstOrDefault();
                        if (next) { next.onClick.Invoke(); continue; }
                    }
                    string[] actions = { "卷宗 1", "下一步", "出發", "離開", "擲行動骰", "繼續", "迎戰", "擲骰 ×", "兩劍連擊", "依序執行", "95%", "讀取戰前" };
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
                importer.SaveAndReimport();
            }
        }
    }
}
