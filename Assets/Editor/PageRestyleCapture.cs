using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.UI;
using System.IO;
using System.Reflection;
using System.Collections;
using System.Linq;

namespace Mumei.EditorTools
{
    public static class PageRestyleCapture
    {
        const BindingFlags F = BindingFlags.Instance | BindingFlags.NonPublic | BindingFlags.Public;
        static string OutDir => System.Environment.GetEnvironmentVariable("PAGE_OUT")
            ?? "/workspace/page-restyle/shots";

        public static void Run()
        {
            if (!Application.isBatchMode) throw new System.InvalidOperationException("Batch mode only");
            Directory.CreateDirectory(OutDir);
            AssetDatabase.Refresh(ImportAssetOptions.ForceUpdate);
            CaptureBases();
            EditorSceneManager.OpenScene("Assets/Scenes/Bootstrap.unity");
            SessionState.SetBool("Mumei.PageRestyleCapture", true);
            EditorApplication.EnterPlaymode();
        }

        public static void CaptureBases()
        {
            Directory.CreateDirectory(OutDir);
            foreach (var key in new[] {"CommonerA","HumanB","HumanC","HumanD","Undead","Giant"})
                CaptureBase(key);
        }

        static void CaptureBase(string key)
        {
            var commoner = Resources.Load<GameObject>("Models/" + key);
            if (!commoner || !commoner.GetComponentInChildren<MeshFilter>())
                throw new System.Exception("Missing base mesh: " + key);
            var preview = new PreviewRenderUtility();
            try
            {
                var model = preview.InstantiatePrefabInScene(commoner);
                model.transform.Rotate(Vector3.up,90,Space.World);
                var meshes = model.GetComponentsInChildren<Renderer>();
                var bounds = meshes[0].bounds;
                foreach (var mesh in meshes) bounds.Encapsulate(mesh.bounds);
                var cam = preview.camera;
                cam.orthographic = true;
                cam.orthographicSize = Mathf.Max(bounds.extents.y, bounds.extents.x * 1.2f) * 1.15f;
                cam.nearClipPlane = bounds.size.y * .01f;
                cam.farClipPlane = bounds.size.y * 8;
                cam.transform.position = bounds.center + Vector3.back * bounds.size.y * 3;
                preview.lights[0].intensity = 1.1f;
                preview.lights[0].transform.rotation = Quaternion.Euler(25,-30,0);
                preview.ambientColor = Color.gray;
                preview.BeginStaticPreview(new Rect(0,0,900,1080));
                preview.Render();
                var image = preview.EndStaticPreview();
                File.WriteAllBytes(Path.Combine(OutDir,key + ".png"),image.EncodeToPNG());
                Debug.Log($"BASE_CAPTURE {key} {bounds.size} texture={meshes[0].sharedMaterial.mainTexture}");
                Object.DestroyImmediate(image);
            }
            finally { preview.Cleanup(); }
        }

        [InitializeOnLoadMethod]
        static void Resume()
        {
            if (!SessionState.GetBool("Mumei.PageRestyleCapture", false)) return;
            EditorApplication.update += Check;
        }

        static void Check()
        {
            if (!EditorApplication.isPlaying || Time.frameCount < 12) return;
            EditorApplication.update -= Check;
            SessionState.EraseBool("Mumei.PageRestyleCapture");
            try
            {
                var g = GameBootstrap.Instance;
                if (g == null) throw new System.Exception("No GameBootstrap");
                g.StartCoroutine(Sequence(g));
            }
            catch (System.Exception e)
            {
                Debug.LogException(e);
                EditorApplication.Exit(1);
            }
        }

        static object Get(object o, string name) => o.GetType().GetField(name, F)?.GetValue(o);
        static void Set(object o, string name, object value)
        {
            var f = o.GetType().GetField(name, F);
            if (f == null) throw new System.Exception("Missing field " + name);
            f.SetValue(o, value);
        }
        static void Call(object o, string name, params object[] args)
        {
            MethodInfo m = null;
            foreach (var cand in o.GetType().GetMethods(F))
            {
                if (cand.Name != name) continue;
                var ps = cand.GetParameters();
                if (ps.Length != args.Length) continue;
                bool ok = true;
                for (int i = 0; i < ps.Length; i++)
                {
                    if (args[i] == null) continue;
                    if (!ps[i].ParameterType.IsInstanceOfType(args[i]) && ps[i].ParameterType != args[i].GetType())
                    {
                        // allow bool boxed etc
                        if (!(ps[i].ParameterType.IsPrimitive && args[i].GetType().IsPrimitive)) { ok = false; break; }
                    }
                }
                if (ok) { m = cand; break; }
            }
            if (m == null) throw new System.Exception("Missing method " + name + " argc=" + args.Length);
            m.Invoke(o, args);
        }

        static void CaptureGeometry(string name)
        {
            var surface = GameObject.Find("LiveStage").GetComponent<RawImage>();
            var source = (RenderTexture)surface.texture;
            var previous = RenderTexture.active;
            var pixels = new Texture2D(source.width,source.height,TextureFormat.RGB24,false);
            try
            {
                RenderTexture.active = source;
                pixels.ReadPixels(new Rect(0,0,source.width,source.height),0,0);
                pixels.Apply();
                File.WriteAllBytes(Path.Combine(OutDir,name+".png"),pixels.EncodeToPNG());
            }
            finally
            {
                RenderTexture.active = previous;
                Object.Destroy(pixels);
            }
        }

        static void Shot(string name)
        {
            if (GameObject.Find("CreateBg") is GameObject backdrop)
            {
                if (backdrop.GetComponent<RawImage>().texture != null)
                    throw new System.Exception("Unexpected creation background: " + name);
                var surface = backdrop.transform.Find("LiveStage")?.GetComponent<RawImage>();
                if (!surface || !surface.isActiveAndEnabled || surface.raycastTarget ||
                    !(surface.texture is RenderTexture targetStage) || !targetStage.IsCreated())
                    throw new System.Exception("Missing active prisoner stage: " + name);
            }
            var path = Path.Combine(OutDir, name + ".png");
            var camera = Camera.main;
            if (camera == null) throw new System.Exception("No Camera.main");
            var canvas = Object.FindObjectOfType<Canvas>();
            if (canvas == null) throw new System.Exception("No Canvas");

            var prevMode = canvas.renderMode;
            var prevCam = canvas.worldCamera;
            var prevClear = camera.clearFlags;
            var prevBg = camera.backgroundColor;
            var prevCulling = camera.cullingMask;
            var target = RenderTexture.GetTemporary(1920, 1080, 24, RenderTextureFormat.ARGB32);
            var previous = RenderTexture.active;
            var pixels = new Texture2D(1920, 1080, TextureFormat.RGB24, false);
            try
            {
                camera.clearFlags = CameraClearFlags.SolidColor;
                camera.backgroundColor = new Color(0.12f, 0.10f, 0.08f, 1f);
                camera.cullingMask = ~0;
                camera.targetTexture = target;
                canvas.renderMode = RenderMode.ScreenSpaceCamera;
                canvas.worldCamera = camera;
                canvas.planeDistance = 1f;
                Canvas.ForceUpdateCanvases();
                camera.Render();
                RenderTexture.active = target;
                pixels.ReadPixels(new Rect(0, 0, 1920, 1080), 0, 0);
                pixels.Apply();
                File.WriteAllBytes(path, pixels.EncodeToPNG());
                Debug.Log("PAGE_SHOT " + path);
            }
            finally
            {
                canvas.renderMode = prevMode;
                canvas.worldCamera = prevCam;
                camera.clearFlags = prevClear;
                camera.backgroundColor = prevBg;
                camera.cullingMask = prevCulling;
                camera.targetTexture = null;
                RenderTexture.active = previous;
                RenderTexture.ReleaseTemporary(target);
                Object.Destroy(pixels);
            }
        }

        static IEnumerator Sequence(GameBootstrap g)
        {
            yield return null;
            yield return new WaitForSecondsRealtime(0.6f);
            Shot("01_title");

            if (Application.isBatchMode) PlayerPrefs.DeleteKey("mumei.test.4");
            GameObject.Find("TitleBtn_0").GetComponent<Button>().onClick.Invoke();
            if (PlayerPrefs.GetInt("mumei.motion", 1) != 0 && !GameObject.Find("PageCurtain"))
                throw new System.Exception("Missing title transition");
            float deadline = Time.realtimeSinceStartup + 5f;
            while (GameObject.Find("PageCurtain") && Time.realtimeSinceStartup < deadline)
                yield return null;
            yield return null;
            if (GameObject.Find("PageCurtain") || !GameObject.Find("IdentityStatusSheet"))
                throw new System.Exception("New game should open appearance directly");
            var nameField = GameObject.Find("NameBox").GetComponent<InputField>();
            if (nameField.text != "無銘") throw new System.Exception("Wrong default character name");
            Shot("02_name");
            CaptureGeometry("CellFront");
            var stageRig = GameObject.Find("PrisonerPreviewRig").GetComponent<TripoProtagonistPreview>();
            stageRig.CaptureView(-24);
            Shot("02_side");
            CaptureGeometry("CellSide");
            stageRig.CaptureView(0);
            if (!Resources.FindObjectsOfTypeAll<GameObject>()
                .Any(go => go.name == "Characters/AnimeA" && go.scene.IsValid()))
                throw new System.Exception("Default build must use first-set AnimeA");
            nameField.onEndEdit.Invoke("  暮鴉 ");
            if (((PlayerProgress)Get(g, "_progress")).HeroNameZh != "暮鴉") throw new System.Exception("Name edit failed");
            nameField.onEndEdit.Invoke("  ");
            if (nameField.text != "無銘") throw new System.Exception("Blank name did not reset");

            Call(g, "Slots", false);
            yield return null; yield return new WaitForSecondsRealtime(0.7f);
            Shot("03_slots_load");

            Call(g, "Settings");
            yield return null; yield return new WaitForSecondsRealtime(0.7f);
            Shot("04_settings");

            // Real overwrite confirmation: Panel plus the confirm option added by Slots(true).
            Call(g, "Panel", "出發時會覆蓋原有旅途");
            UnityEngine.Events.UnityAction confirm = () => { };
            Call(g, "Option", "確認新旅途", 0f, confirm);
            yield return null; yield return new WaitForSecondsRealtime(0.7f);
            Shot("05_panel_overwrite");

            g.TestOpenCreation(1);
            yield return null; yield return new WaitForSecondsRealtime(0.7f);
            Shot("06_creation_identity");
            var previewRig = GameObject.Find("PrisonerPreviewRig");
            var mapGroup = GameObject.Find("MapRoot").GetComponent<CanvasGroup>();
            foreach (var control in new[] { "Next_hair", "Next_hair", "Prev_hair", "Next_beard", "Next_skin", "Next_build", "Prev_build", "Next_scar", "MaskToggle", "MaskToggle" })
            {
                var button = GameObject.Find(control).GetComponent<Button>();
                var value = button.transform.parent.Find("Value").GetComponent<Text>();
                string previous = value.text;
                int build = ((PlayerProgress)Get(g, "_progress")).BodyBuild;
                button.onClick.Invoke();
                yield return null;
                if (control.EndsWith("_build") && build == ((PlayerProgress)Get(g, "_progress")).BodyBuild)
                    throw new System.Exception("Body build did not change the preview.");
                if (!value || value.text == previous || !previewRig || mapGroup.alpha < .999f || GameObject.Find("PageCurtain"))
                    throw new System.Exception("Appearance change failed or replayed page transition: " + control);
            }
            yield return new WaitForSecondsRealtime(.4f);
            if (GameObject.Find("GoldSweep")) throw new System.Exception("Selection effect did not finish.");

            var model = previewRig.GetComponent<TripoProtagonistPreview>();
            foreach (string folder in new[] { "", "Alternate/" })
            foreach (string key in new[] { "AnimeA", "AnimeB", "AnimeC", "AnimeD", "AnimeUndead", "AnimeGiant" })
            {
                model.ShowCharacter(new PlayerProgress(), folder + key);
                foreach (PlayerMove move in System.Enum.GetValues(typeof(PlayerMove)))
                {
                    model.PlayMove(move);
                    yield return null;
                }
                yield return new WaitForSecondsRealtime(.2f);
                Shot("Rig_" + (folder == "" ? "" : "Alt") + key);
            }
            model.ShowBody(new PlayerProgress { Hair = 1 });
            model.PlayMove(PlayerMove.Idle);
            yield return null;
            Shot("06_hair");
            model.ShowBody(new PlayerProgress { Helmet = EquipmentItem.Armor(true) });
            yield return null;
            Shot("06_helmet");
            model.ShowBody((PlayerProgress)Get(g, "_progress"));
            foreach (PlayerMove action in System.Enum.GetValues(typeof(PlayerMove)))
            {
                model.PlayMove(action);
                yield return new WaitForSecondsRealtime(.22f);
                Shot("06_" + action);
            }
            var customName = GameObject.Find("NameBox").GetComponent<InputField>();
            customName.text = "暮鴉";
            customName.onEndEdit.Invoke(customName.text);
            Call(g, "BackstoryStep");
            void CheckNameplate()
            {
                if (GameObject.Find("PrisonerNameplate").transform.Find("Name").GetComponent<Text>().text != "暮鴉")
                    throw new System.Exception("Player name missing from creation preview.");
            }
            yield return null; yield return new WaitForSecondsRealtime(0.7f);
            Shot("07_creation_backstory");

            foreach (var heading in new[] { "入獄前身份", "入罪緣由", "越獄之夜" })
            {
                var column = GameObject.Find("QCol_" + heading);
                CheckNameplate();
                if (!column || !GameObject.Find("PrisonerPreviewRig"))
                    throw new System.Exception("Missing backstory question or preview: " + heading);
                var advance = GameObject.Find("BackstoryNext").GetComponent<Button>();
                if (advance.interactable) throw new System.Exception("Unanswered question allowed advance.");
                var answers = column.GetComponentsInChildren<Button>();
                answers[0].onClick.Invoke();
                answers[1].onClick.Invoke();
                yield return new WaitForSecondsRealtime(.5f);
                if (!column || !advance.interactable || answers[0].transform.Find("Selected").gameObject.activeSelf ||
                    !answers[1].transform.Find("Selected").gameObject.activeSelf)
                    throw new System.Exception("Selection must stay on the current question and allow changes.");
                if (heading == "入獄前身份") Shot("07a_selected");
                advance.onClick.Invoke();
                yield return new WaitForSecondsRealtime(.7f);
                if (heading == "入獄前身份") Shot("07b_reason");
                if (heading == "入罪緣由") Shot("07c_escape");
            }
            if (!GameObject.Find("BannerControls"))
                throw new System.Exception("Final choice did not open banner selection.");
            yield return null; yield return new WaitForSecondsRealtime(0.7f);
            var bannerPanel = GameObject.Find("BannerControls");
            CheckNameplate();
            var prisoner = GameObject.Find("PrisonerPreviewRig");
            foreach (var id in new[] {"Btn_隨機戰旗","Shape_5","Dye_5","Crest_11","Metal_5"})
            {
                GameObject.Find(id).GetComponent<Button>().onClick.Invoke();
                yield return null;
                if (!prisoner || !bannerPanel || GameObject.Find("PageCurtain") || mapGroup.alpha < .999f)
                    throw new System.Exception("Banner selection rebuilt the page: " + id);
            }
            var preview = bannerPanel.transform.parent.Find("Standard").GetComponent<Image>();
            var symbol = preview.transform.Find("Crest").GetComponent<Image>();
            if (!preview.sprite || !symbol.sprite) throw new System.Exception("Missing banner artwork.");
            Shot("08_creation_banner");
            var unlock = GameObject.Find("PrisonUnlock").GetComponent<Button>();
            if (!unlock.image.sprite || unlock.GetComponentInChildren<Text>().text.Length != 0)
                throw new System.Exception("Departure must use only the prison unlock icon.");
            var clothSprite = preview.sprite;
            var crestSprite = symbol.sprite;
            unlock.onClick.Invoke();
            yield return new WaitForSecondsRealtime(.9f);
            if (!g.Progress.IsUnarmed || GameObject.Find("EscapeRack") || g.Progress.Inventory.Any(item => item.IsWeapon))
                throw new System.Exception("Unexpected starting weapon");
            yield return null;
            var standard = ((Transform)Get(g,"pennant")).Find("Standard");
            if (standard.GetComponent<Image>().sprite != clothSprite || standard.Find("Crest").GetComponent<Image>().sprite != crestSprite)
                throw new System.Exception("Map standard differs from the banner preview.");

            // Map + bag: seed a fresh run
            var prog = new PlayerProgress();
            prog.HeroNameZh = "無銘之徒";
            prog.Weapon = EquipmentItem.Fist();
            Set(g, "_progress", prog);
            Set(g, "slot", 1);
            Call(g, "NextRegion", "");
            yield return null; yield return new WaitForSecondsRealtime(0.45f);
            Shot("09_map");
            void CheckFlagCenter()
            {
                var pole = (RectTransform)Get(g, "pennant");
                var flag = pole.Find("Standard");
                if (pole.parent.InverseTransformPoint(flag.position).sqrMagnitude > 1f)
                    throw new System.Exception("Detail camera lost the player flag.");
            }
            CheckFlagCenter();
            prog.BodyWounds[(int)BodyPart.LeftLeg] = 2;
            prog.BodyWounds[(int)BodyPart.RightArm] = 1;
            var restored = JsonUtility.FromJson<PlayerProgress>(JsonUtility.ToJson(prog));
            if (restored.BodyWounds[(int)BodyPart.LeftLeg] != 2 || restored.BodyWounds[(int)BodyPart.RightLeg] != 0)
                throw new System.Exception("Leg wounds did not round-trip independently.");

            Set(g, "overview", true);
            Call(g, "ShowMap");
            yield return null; yield return new WaitForSecondsRealtime(0.7f);
            Shot("09b_map_overview");
            var figure = GameObject.Find("MapBody").transform;
            if (figure.Find("LeftLeg").GetComponent<Image>().color ==
                figure.Find("RightLeg").GetComponent<Image>().color)
                throw new System.Exception("Map leg wound colors should differ.");
            prog.Equip(EquipmentItem.PeasantHood());
            prog.Equip(EquipmentItem.PeasantTunic());
            prog.AddToPack(EquipmentItem.BanditBlade());
            prog.AddToPack(EquipmentItem.RoundShield());
            prog.AddToPack(EquipmentItem.HealingPotion());
            prog.AddToPack(EquipmentItem.Bandage());
            Set(g, "overview", false);
            Call(g, "ShowMap");
            yield return null; yield return new WaitForSecondsRealtime(0.7f);

            var bagButton = GameObject.Find("Btn_行囊");
            GameObject.Find("Btn_設定").GetComponent<Button>().onClick.Invoke();
            yield return new WaitForSecondsRealtime(.4f);
            var menu = GameObject.Find("MapMenu").transform.Find("Dialog");
            Shot("09_map_menu");
            foreach (var label in new[] { "設定", "儲存遊戲", "載入遊戲", "退出遊戲" })
                if (!menu.Find("Btn_" + label)) throw new System.Exception("Missing menu action: " + label);
            menu.Find("Btn_儲存遊戲").GetComponent<Button>().onClick.Invoke();
            menu.Find("Btn_退出遊戲").GetComponent<Button>().onClick.Invoke();
            GameObject.Find("Btn_取消").GetComponent<Button>().onClick.Invoke();
            menu.Find("Btn_×").GetComponent<Button>().onClick.Invoke();
            yield return null;
            if (!bagButton || GameObject.Find("MapMenu") || GameObject.Find("ExitConfirmation"))
                throw new System.Exception("Closing the menu must preserve the map.");
            if (GameObject.Find("MapBagPopup"))
                throw new System.Exception("Inventory opened before the map button was pressed.");
            bagButton.GetComponent<UnityEngine.UI.Button>().onClick.Invoke();
            var bagFade = GameObject.Find("MapBagPopup").GetComponent<CanvasGroup>();
            if (PlayerPrefs.GetInt("mumei.motion", 1) != 0 && (!bagFade || bagFade.alpha != 0f))
                throw new System.Exception("Bag should start transparent.");
            yield return new WaitForSecondsRealtime(0.7f);
            if (bagFade && bagFade.alpha != 1f)
                throw new System.Exception("Bag entrance did not finish.");
            Shot("10_bag");
            GameObject.Find("Btn_收起行囊").GetComponent<UnityEngine.UI.Button>().onClick.Invoke();
            yield return null;
            if (!bagButton || GameObject.Find("MapBagPopup"))
                throw new System.Exception("Closing the inventory must preserve the map.");

            // Shop / rest / event via reflection if methods exist
            var map = Get(g, "_map") as MapGenerator;
            if (map != null && map.Nodes != null)
            {
                var destination = map.Nodes.First(n => n.Available && n.Id != (int)Get(g, "_currentNodeId"));
                destination.Cleared = true;
                Call(g, "ShowMap");
                yield return null;
                g.StartCoroutine("Travel", destination.Id);
                yield return new WaitForSecondsRealtime(.2f);
                CheckFlagCenter();
                yield return new WaitForSecondsRealtime(.6f);
                if ((int)Get(g,"_currentNodeId") != destination.Id) throw new System.Exception("Travel failed.");
                CheckFlagCenter();
                Shot("10b_arrival");
                MapNode shop = null, rest = null, ev = null, chest = null;
                foreach (var n in map.Nodes)
                {
                    if (n == null) continue;
                    if (shop == null && n.Type == NodeType.Shop) shop = n;
                    if (rest == null && n.Type == NodeType.Rest) rest = n;
                    if (ev == null && n.Type == NodeType.Event) ev = n;
                    if (chest == null && n.Type == NodeType.Chest) chest = n;
                }
                if (shop != null)
                {
                    Call(g, "MeetMerchant", shop);
                    yield return new WaitForSecondsRealtime(.5f);
                    yield return WaitForArrival();
                    Shot("11_merchant");
                    var traveller = (PlayerProgress)Get(g,"_progress");
                    int credit = traveller.Credit, turns = traveller.Turns;
                    GameObject.Find("Btn_打聽消息").GetComponent<Button>().onClick.Invoke();
                    GameObject.Find("Btn_襲擊商人").GetComponent<Button>().onClick.Invoke();
                    GameObject.Find("Btn_取消").GetComponent<Button>().onClick.Invoke();
                    yield return null;
                    if (credit != traveller.Credit || turns != traveller.Turns || GameObject.Find("MerchantWarning"))
                        throw new System.Exception("Cancelled attack changed encounter state");
                    GameObject.Find("Btn_查看商品").GetComponent<Button>().onClick.Invoke();
                    yield return null; yield return new WaitForSecondsRealtime(0.7f);
                    Shot("11_shop");
                }
                if (rest != null)
                {
                    Call(g, "DoRest", rest);
                    yield return null; yield return new WaitForSecondsRealtime(0.7f);
                    yield return WaitForArrival();
                    Shot("12_rest");
                    GameObject.Find("NodeResult").transform.Find("Dialog/Btn_繼續").GetComponent<Button>().onClick.Invoke();
                    yield return null;
                }
                if (ev != null)
                {
                    void Pick(int count, System.Func<int,bool> match)
                    {
                        for (int seed = 0; seed < 1000; seed++)
                        {
                            UnityEngine.Random.InitState(seed);
                            if (!match(UnityEngine.Random.Range(0,count))) continue;
                            UnityEngine.Random.InitState(seed);
                            return;
                        }
                        throw new System.Exception("No deterministic event roll");
                    }

                    var bridge = ExploreEventCatalog.All.Find(e => e.TitleZh == "斷橋");
                    var here = map.Nodes[(int)Get(g,"_currentNodeId")];
                    ev = here.NextIds.Select(id => map.Nodes[id])
                        .First(n => n.Available && n.Id != map.Hunter && n.Id != map.Hero);
                    ev.Type = NodeType.Event;
                    ev.TitleZh = "斷橋驗收";
                    ev.Cleared = false;
                    ev.Reachable = true;
                    Call(g,"ShowMap");
                    yield return null;
                    var eventButton = GameObject.Find("Btn_斷橋驗收")?.GetComponent<Button>();
                    if (!eventButton || !eventButton.IsInteractable())
                        throw new System.Exception("Adjacent event map button is not available");
                    Pick(ExploreEventCatalog.All.Count, i => ExploreEventCatalog.All[i] == bridge);
                    eventButton.onClick.Invoke();
                    float arrivalDeadline = Time.unscaledTime + 4f;
                    while (!GameObject.Find("StageArrival") && Time.unscaledTime < arrivalDeadline) yield return null;
                    if ((int)Get(g,"_currentNodeId") != ev.Id || !GameObject.Find("StageArrival"))
                        throw new System.Exception("Map event did not start its arrival sequence");
                    yield return new WaitForSecondsRealtime(.55f);
                    var rollEvent = GameObject.Find("Btn_擲行動骰")?.GetComponent<Button>();
                    bool ButtonIsTopHit(Button button)
                    {
                        if (!button) return false;
                        Canvas.ForceUpdateCanvases();
                        var pointer = new UnityEngine.EventSystems.PointerEventData(UnityEngine.EventSystems.EventSystem.current)
                        {
                            position = RectTransformUtility.WorldToScreenPoint(null, button.transform.position)
                        };
                        var hits = new System.Collections.Generic.List<UnityEngine.EventSystems.RaycastResult>();
                        UnityEngine.EventSystems.EventSystem.current.RaycastAll(pointer,hits);
                        return hits.Count > 0 && hits[0].gameObject.transform.IsChildOf(button.transform);
                    }
                    if (!GameObject.Find("StageArrival") || ButtonIsTopHit(rollEvent))
                        throw new System.Exception("Event roll can receive pointer input during arrival");
                    Shot("13_arrival");
                    yield return WaitForArrival();
                    Shot("13_event");
                    var eventBackdrop = GameObject.Find("ParchBg");
                    rollEvent = GameObject.Find("Btn_擲行動骰")?.GetComponent<Button>();
                    if (!rollEvent || !rollEvent.IsInteractable() || !ButtonIsTopHit(rollEvent))
                        throw new System.Exception("Event roll is not clickable after arrival");
                    int gold = g.Progress.Gold;
                    var faces = g.Progress.BuildDieFaces();
                    Pick(faces.Count, i => ExploreEventCatalog.Matches(faces[i], bridge.Required));
                    rollEvent.onClick.Invoke();
                    rollEvent.onClick.Invoke();
                    yield return null;
                    if (!GameObject.Find("EventChange") || GameObject.Find("Btn_擲行動骰") ||
                        !eventBackdrop || GameObject.Find("ParchBg") != eventBackdrop || g.Progress.Gold != gold + 5)
                        throw new System.Exception("Event result must show the resource change and hide the roll");
                    Shot("13_event_result");
                    GameObject.Find("Btn_繼續").GetComponent<Button>().onClick.Invoke();
                    yield return null;
                    if (!ev.Cleared || GameObject.Find("EventChange")) throw new System.Exception("Event did not return to map");

                    var ambush = ExploreEventCatalog.All.Find(e => e.FailStartsCombat);
                    // This capture reuses an event node to exercise the independent ambush branch.
                    ev.Cleared = false;
                    Pick(ExploreEventCatalog.All.Count, i => ExploreEventCatalog.All[i] == ambush);
                    Call(g, "StartEvent", ev);
                    yield return null;
                    yield return WaitForArrival();
                    int hp = g.Progress.Hp;
                    faces = g.Progress.BuildDieFaces();
                    Pick(faces.Count, i => !ExploreEventCatalog.Matches(faces[i], ambush.Required));
                    rollEvent = GameObject.Find("Btn_擲行動骰").GetComponent<Button>();
                    rollEvent.onClick.Invoke();
                    rollEvent.onClick.Invoke();
                    yield return null;
                    var fight = GameObject.Find("Btn_迎戰");
                    if (!fight || g.Progress.Hp != hp - ambush.FailDamage)
                        throw new System.Exception("Ambush must apply damage once and offer combat");
                    Shot("13_event_ambush");
                    fight.GetComponent<Button>().onClick.Invoke();
                    yield return null;
                    if (!GameObject.Find("StageArrival") ||
                        ButtonIsTopHit(GameObject.Find("RollHit")?.GetComponent<Button>()))
                        throw new System.Exception("Combat dice can receive pointer input during ambush arrival");
                    yield return WaitForArrival();
                    var combatDice = GameObject.Find("RollHit")?.GetComponent<Button>();
                    if (!combatDice || !combatDice.IsInteractable() || !ButtonIsTopHit(combatDice))
                        throw new System.Exception("Combat dice are not clickable after ambush arrival");
                    Shot("13_event_combat");
                    Call(g, "ShowMap");
                    yield return null;
                }
                if (chest != null)
                {
                    Call(g, "DoChest", chest);
                    yield return null; yield return new WaitForSecondsRealtime(0.7f);
                    yield return WaitForArrival();
                    Shot("14_chest");
                    GameObject.Find("NodeResult").transform.Find("Dialog/Btn_繼續").GetComponent<Button>().onClick.Invoke();
                    yield return null;
                }
            }

            g.TestStartBattleBare();
            yield return null; yield return new WaitForSecondsRealtime(0.5f);
            Shot("15_arrival");
            yield return new WaitForSecondsRealtime(.48f);
            Shot("15_follow");
            yield return WaitForArrival();
            Shot("15_battle");

            var duel = (CombatController)Get(g, "_combat");
            Button DiceButton(string id) => GameObject.Find(id).GetComponent<Button>();
            DiceButton("RollHit").onClick.Invoke();
            yield return null;
            Shot("15a_open");
            DiceButton("Btn_返回換裝").onClick.Invoke();
            yield return null;
            if (duel.Phase != CombatPhase.PlayerRoll) throw new System.Exception("Premature roll");
            DiceButton("RollHit").onClick.Invoke();
            var throwButton = DiceButton("Btn_擲骰子");
            throwButton.onClick.Invoke();
            var result = duel.PendingActions.ToArray();
            throwButton.onClick.Invoke();
            yield return new WaitForSecondsRealtime(.25f);
            Shot("15b_throw");
            yield return new WaitForSecondsRealtime(.4f);
            Shot("15c_bounce");
            yield return new WaitForSecondsRealtime(1.7f);
            if (!result.SequenceEqual(duel.PendingActions) || !DiceButton("Btn_依序執行").IsInteractable())
                throw new System.Exception("Dice failed to settle");
            Shot("16_battle_roll");
            if (result.Length != 3 || result.Any(face => face != DieFace.Attack && face != DieFace.Defense))
                throw new System.Exception("Invalid unarmed dice");
            var held = DiceButton("Die_0").image.rectTransform.anchoredPosition;
            if (!DiceButton("Btn_重擲").IsInteractable()) throw new System.Exception("Unarmed reroll disabled");
            DiceButton("Die_0").onClick.Invoke();
            yield return null;
            if (DiceButton("Die_0").image.rectTransform.anchoredPosition != held)
                throw new System.Exception("Lock changed landing position");
            DiceButton("Btn_重擲").onClick.Invoke();
            yield return new WaitForSecondsRealtime(.4f);
            if (DiceButton("Die_0").image.rectTransform.anchoredPosition != new Vector2(0,-155) || duel.PendingActions[0] != result[0])
                throw new System.Exception("Locked die failed to dock");
            Shot("16a_locked");
            yield return new WaitForSecondsRealtime(1.8f);
            if (duel.Dice.CanReroll || duel.PendingActions[0] != result[0])
                throw new System.Exception("Reroll limit or lock failed");
            DiceButton("Die_0").onClick.Invoke();
            duel.PendingActions[0] = DieFace.Attack;
            Call(g, "ChooseTarget");
            yield return null;
            yield return new WaitForSecondsRealtime(.5f);
            foreach (BodyPart part in System.Enum.GetValues(typeof(BodyPart)))
                if (!GameObject.Find("Target_" + part)) throw new System.Exception("Missing target: " + part);
            var armCard = GameObject.Find("Target_RightArm");
            var pointer = new UnityEngine.EventSystems.PointerEventData(UnityEngine.EventSystems.EventSystem.current);
            UnityEngine.EventSystems.ExecuteEvents.Execute(armCard, pointer, UnityEngine.EventSystems.ExecuteEvents.pointerEnterHandler);
            yield return new WaitForSecondsRealtime(.25f);
            Shot("16b_targets");
            UnityEngine.EventSystems.ExecuteEvents.Execute(armCard, pointer, UnityEngine.EventSystems.ExecuteEvents.pointerExitHandler);

            DiceButton("Target_Torso").onClick.Invoke();
            yield return new WaitForSecondsRealtime(.74f);
            Shot("16c_enemy_action");
            while ((bool)Get(g,"animating")) yield return null;
            g.TestOpenBattleBagEquipped();
            yield return null; yield return new WaitForSecondsRealtime(0.7f);
            Shot("17_battle_bag");

            foreach (var key in new[] {"stage_01_ashwood_ferry","stage_08_plains_road","stage_06_ruined_chapel",
                "stage_10_swamp_marsh","stage_15_war_camp","stage_02_coldbell_keep","stage_07_harbor_dock",
                "stage_04_city_street","stage_05_sewer","stage_11_castle_ramparts","stage_03_molten_court",
                "stage_09_desert_canyon","stage_14_cliff_bridge","stage_13_colosseum","stage_12_throne_hall"})
            {
                bool boss = key.EndsWith("war_camp") || key.EndsWith("castle_ramparts") || key.EndsWith("throne_hall");
                g.TestShowStage(key,false,boss,boss ? "boss" : "bandit");
                yield return WaitForArrival();
                yield return null;
                yield return new WaitForSecondsRealtime(.35f);
                Shot("17_" + key);
            }

            Call(g, "GameOver");
            yield return null; yield return new WaitForSecondsRealtime(0.7f);
            Shot("18_gameover");

            Call(g, "Panel", "銘兵歸還");
            yield return null; yield return new WaitForSecondsRealtime(0.7f);
            Shot("18b_ending");

            Call(g, "ShowHelp");
            yield return null; yield return new WaitForSecondsRealtime(0.7f);
            Shot("19_help");

            Debug.Log("PAGE_RESTYLE_CAPTURE_DONE");
            EditorApplication.Exit(0);
        }

        static IEnumerator WaitForArrival()
        {
            yield return null;
            while (GameObject.Find("StageArrival")) yield return null;
        }
    }
}
