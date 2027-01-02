using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;
using UnityEngine.EventSystems;
using UnityEngine.SceneManagement;

namespace Mumei
{
    /// <summary>
    /// Runtime-built prototype for 《無銘之途》.
    /// Drop this on an empty GameObject in Bootstrap scene (or use Editor menu).
    /// </summary>
    public partial class GameBootstrap : MonoBehaviour
    {
        public static GameBootstrap Instance;

        PlayerProgress _progress;
        MapGenerator _map;
        CombatController _combat = new CombatController();
        ExploreEventDef _currentEvent;
        GamePhase _phase = GamePhase.Title;
        int _currentNodeId = -1;
        bool fightingHero;
        bool fightingMerchant;
        bool animating;
        bool _eventRolled;
        DieFace _eventRoll;
        string _toast = "";
        float _toastTimer;

        // UI
        Canvas _canvas;
        Text _titleText;
        Text _statusText;
        Text _logText;
        Text _hintText;
        Transform _mapRoot;
        Transform _combatRoot;
        Transform _eventRoot;
        Transform _diceRoot;
        Image _bgImage;
        readonly List<GameObject> _temp = new List<GameObject>();

        // Combat view (Unicorn Overlord direct left-vs-right foreground face-off — no 5-lane tiles)
        Image _playerImg;
        Image _enemyImg;
        HumanoidPaperDollRig _playerRig;
        TripoProtagonistPreview _tripoPreview;
        Image _playerShadow;
        float _playerRigScale = 1.24f;
        Image _heldWeapon;
        Image _heldShield;
        Text _playerHpText;
        Text _enemyHpText;
        Text _playerBlockText;
        Text _enemyBlockText;
        Image _playerHpFill;
        Image _enemyHpFill;
        public PlayerProgress Progress => _progress;
        public CombatController Combat => _combat;

        void Awake()
        {
            Instance = this;
            ApplyPreferences();
            music = gameObject.AddComponent<AudioSource>();
            effects = gameObject.AddComponent<AudioSource>();
            music.clip = Resources.Load<AudioClip>("road");
            music.loop = true;
            music.volume = PlayerPrefs.GetFloat("mumei.music", .7f);
            effects.volume = PlayerPrefs.GetFloat("mumei.effects", .8f);
            clickSound = Resources.Load<AudioClip>("pick");
            impactSound = Resources.Load<AudioClip>("impact");
            guardSound = Resources.Load<AudioClip>("guard_ring");
            whooshSound = Resources.Load<AudioClip>("blade_air");
            music.Play();
            _progress = new PlayerProgress();
            BuildUi();
            ShowTitle();
        }

        void Update()
        {
            if (_phase == GamePhase.Combat && !animating && _combat.Player != null && _combat.Enemy != null)
            {
                if (_playerRig != null) _playerRig.Root.anchoredPosition = FighterPoint(_combat.Player);
                if (_tripoPreview != null) _tripoPreview.SetAnchoredPosition(FighterPoint(_combat.Player));
            }
            if (_toastTimer > 0f)
            {
                _toastTimer -= Time.deltaTime;
                if (_toastTimer <= 0f) _toast = "";
            }
            RefreshStatus();
        }

        #region UI Build
        void BuildUi()
        {
            var camGo = new GameObject("Main Camera");
            var cam = camGo.AddComponent<Camera>();
            cam.clearFlags = CameraClearFlags.SolidColor;
            cam.backgroundColor = new Color(0.08f, 0.09f, 0.12f);
            cam.orthographic = true;
            camGo.tag = "MainCamera";
            camGo.AddComponent<AudioListener>();

            var canvasGo = new GameObject("Canvas");
            _canvas = canvasGo.AddComponent<Canvas>();
            _canvas.renderMode = RenderMode.ScreenSpaceOverlay;
            var scaler = canvasGo.AddComponent<CanvasScaler>();
            scaler.uiScaleMode = CanvasScaler.ScaleMode.ScaleWithScreenSize;
            scaler.referenceResolution = new Vector2(1280, 720);
            scaler.screenMatchMode = CanvasScaler.ScreenMatchMode.Expand;
            canvasGo.AddComponent<GraphicRaycaster>();

            var es = new GameObject("EventSystem");
            es.AddComponent<UnityEngine.EventSystems.EventSystem>();
            es.AddComponent<UnityEngine.EventSystems.StandaloneInputModule>();

            // Background
            var bg = CreateImage(canvasGo.transform, "BG", new Vector2(0, 0), new Vector2(1280, 720));
            bg.color = Color.white;
            _bgImage = bg;
            SetBg("bg_map");

            _titleText = CreateText(canvasGo.transform, "Title", 36, TextAnchor.UpperCenter,
                new Vector2(0, 300), new Vector2(1000, 60), "無銘之途");
            _titleText.fontStyle = FontStyle.Bold;

            _statusText = CreateText(canvasGo.transform, "Status", 18, TextAnchor.UpperLeft,
                new Vector2(-520, 320), new Vector2(480, 80), "");

            _hintText = CreateText(canvasGo.transform, "Hint", 18, TextAnchor.LowerCenter,
                new Vector2(0, -320), new Vector2(1100, 40), "");

            _logText = CreateText(canvasGo.transform, "Log", 16, TextAnchor.LowerLeft,
                new Vector2(-400, -200), new Vector2(520, 200), "");
            _logText.alignment = TextAnchor.LowerLeft;

            _mapRoot = new GameObject("MapRoot",typeof(RectTransform),typeof(CanvasGroup)).transform;
            _mapRoot.SetParent(canvasGo.transform, false);

            _combatRoot = new GameObject("CombatRoot").transform;
            _combatRoot.SetParent(canvasGo.transform, false);

            _eventRoot = new GameObject("EventRoot").transform;
            _eventRoot.SetParent(canvasGo.transform, false);

            _diceRoot = new GameObject("DiceRoot",typeof(RectTransform)).transform;
            _diceRoot.SetParent(canvasGo.transform, false);
            var diceRect = (RectTransform)_diceRoot;
            diceRect.anchorMin = Vector2.zero;
            diceRect.anchorMax = Vector2.one;
            diceRect.sizeDelta = Vector2.zero;
        }

        Text CreateText(Transform parent, string name, int size, TextAnchor anchor, Vector2 pos, Vector2 sizeDelta, string msg)
        {
            var go = new GameObject(name);
            go.transform.SetParent(parent, false);
            var t = go.AddComponent<Text>();
            t.font = UiUtil.DefaultFont();
            t.fontSize = size;
            t.color = new Color(0.95f, 0.92f, 0.85f);
            t.alignment = anchor;
            t.supportRichText = false;
            t.horizontalOverflow = HorizontalWrapMode.Wrap;
            t.verticalOverflow = VerticalWrapMode.Overflow;
            t.text = msg;
            var rt = t.rectTransform;
            rt.sizeDelta = sizeDelta;
            rt.anchoredPosition = pos;
            // outline-ish shadow
            var outline = go.AddComponent<Outline>();
            outline.effectColor = new Color(0, 0, 0, 0.7f);
            outline.effectDistance = new Vector2(1, -1);
            return t;
        }

        Image CreateImage(Transform parent, string name, Vector2 pos, Vector2 size)
        {
            var go = new GameObject(name);
            go.transform.SetParent(parent, false);
            var img = go.AddComponent<Image>();
            var rt = img.rectTransform;
            rt.sizeDelta = size;
            rt.anchoredPosition = pos;
            return img;
        }

        void Frame(Image image,string style)
        {
            image.sprite = LoadSprite("ui_"+style);
            image.type = Image.Type.Sliced;
            image.pixelsPerUnitMultiplier = 3;
            image.color = Color.white;
        }

        Button CreateButton(Transform parent, string label, Vector2 pos, Vector2 size, UnityEngine.Events.UnityAction onClick)
        {
            var img = CreateImage(parent, "Btn_" + label, pos, size);
            if (label.Length > 0 && !label.EndsWith("%"))
                Frame(img,label.StartsWith("擲骰") || label=="依序執行" ? "wine" : "brass");
            var btn = img.gameObject.AddComponent<Button>();
            btn.targetGraphic = img;
            var colors = btn.colors;
            colors.normalColor = Color.white;
            colors.highlightedColor = new Color(1.35f,1.28f,1.13f);
            colors.pressedColor = new Color(.78f,.7f,.62f);
            colors.fadeDuration = .09f;
            btn.colors = colors;
            btn.onClick.AddListener(() => effects.PlayOneShot(clickSound));
            btn.onClick.AddListener(onClick);
            var txt = CreateText(img.transform, "Label", 20, TextAnchor.MiddleCenter, Vector2.zero, size, label);
            txt.raycastTarget = false;
            if (label.Length > 0 && !label.EndsWith("%"))
            {
                txt.color = Ink;
                var ol = txt.GetComponent<Outline>();
                if (ol != null) ol.enabled = false;
            }
            return btn;
        }
        #endregion

        Sprite LoadSprite(string resourceName)
        {
            var s = Resources.Load<Sprite>("Sprites/" + resourceName);
            if (s != null) return s;
            // Fallback: load texture and wrap
            var tex = Resources.Load<Texture2D>("Sprites/" + resourceName);
            if (tex != null)
                return Sprite.Create(tex, new Rect(0, 0, tex.width, tex.height), new Vector2(0.5f, 0.5f), 100f);
            // nested
            s = Resources.Load<Sprite>("Sprites/UI/" + resourceName);
            if (s != null) return s;
            tex = Resources.Load<Texture2D>("Sprites/UI/" + resourceName);
            if (tex != null)
                return Sprite.Create(tex, new Rect(0, 0, tex.width, tex.height), new Vector2(0.5f, 0.5f), 100f);
            return null;
        }

        void SetBg(string name)
        {
            var sp = LoadSprite(name);
            if (sp != null) { _bgImage.sprite = sp; _bgImage.color = Color.white; }
            else _bgImage.color = new Color(0.12f, 0.14f, 0.18f);
        }

        void ClearTemp(Transform root)
        {
            for (int i = root.childCount - 1; i >= 0; i--)
            {
                root.GetChild(i).gameObject.SetActive(false);
                Destroy(root.GetChild(i).gameObject);
            }
        }

        void RefreshStatus()
        {
            string toastLine = string.IsNullOrEmpty(_toast) ? "" : ("\n" + _toast);
            _statusText.text = _progress.HeroNameZh +
                "  HP " + _progress.Hp + "/" + _progress.MaxHp +
                "  金幣 " + _progress.Gold +
                "  骰×" + _progress.DiceCount +
                "  武器：" + (_progress.Weapon != null ? _progress.Weapon.NameZh : "無") +
                toastLine;
        }

        void Toast(string msg)
        {
            _toast = msg;
            _toastTimer = 3.5f;
        }

        #region Title / Map
        void ShowTitle()
        {
            ResetRichMotion();
            SetDefaultHudVisible(true);
            _phase = GamePhase.Title;
            ClearTemp(_mapRoot);
            ClearTemp(_combatRoot);
            ClearTemp(_eventRoot);
            ClearTemp(_diceRoot);
            SetDefaultHudVisible(false);
            var cover = CreateImage(_mapRoot, "Title", Vector2.zero, new Vector2(1280,720));
            cover.sprite = LoadSprite("title_bg_plate");
            cover.raycastTarget = false;
            BuildTitleBackgroundMotion();
            TitleMenu(0, 346.667f, 58.333f, 360f, 54f, 0.0f, StartRun);
            TitleMenu(1, 346.667f, -21.667f, 360f, 54f, 0.9f, () => LoadRun(PlayerPrefs.GetInt(LastSlotKey, 1)));
            TitleMenu(2, 346.667f, -96.333f, 360f, 54f, 1.8f, () => Slots(false));
            TitleMenu(3, 346.667f, -171.0f, 360f, 54f, 2.7f, Settings);
            TitleMenu(4, 346.667f, -246f, 360f, 54f, 3.6f, ConfirmExit);
        }



        void BuildTitleBackgroundMotion()
        {
            var clip = Resources.Load<UnityEngine.Video.VideoClip>("TitleDawn");
            if (clip != null)
            {
                var layer = new GameObject("TitleFilm", typeof(RawImage)).GetComponent<RawImage>();
                layer.transform.SetParent(_mapRoot, false);
                layer.rectTransform.sizeDelta = new Vector2(1280, 720);
                layer.raycastTarget = false;
                layer.enabled = false;
                var player = layer.gameObject.AddComponent<UnityEngine.Video.VideoPlayer>();
                player.playOnAwake = false;
                player.clip = clip;
                player.renderMode = UnityEngine.Video.VideoRenderMode.APIOnly;
                player.audioOutputMode = UnityEngine.Video.VideoAudioOutputMode.None;
                player.isLooping = true;
                player.sendFrameReadyEvents = true;
                player.frameReady += (source, frame) =>
                {
                    layer.texture = source.texture;
                    layer.enabled = true;
                    source.sendFrameReadyEvents = false;
                };
                player.Play();
                var logoLayer = new GameObject("TitleLogo", typeof(RawImage)).GetComponent<RawImage>();
                logoLayer.transform.SetParent(_mapRoot, false);
                logoLayer.rectTransform.anchoredPosition = new Vector2(340, 240);
                logoLayer.rectTransform.sizeDelta = new Vector2(560, 200);
                logoLayer.texture = Resources.Load<Texture2D>("DawnLettering");
                logoLayer.raycastTarget = false;
                var lettering = CreateImage(_mapRoot, "TitleLettering", new Vector2(340, 240), new Vector2(560, 200));
                lettering.sprite = LoadSprite("title_bg_plate");
                lettering.raycastTarget = false;
                var shine = new Material(Shader.Find("UI/TitleSunShimmer"));
                shine.SetFloat("_Logo", 1f);
                lettering.material = shine;
                lettering.gameObject.AddComponent<TitleBackgroundMotion>().BindLettering(shine);
                return;
            }
            // Layer order: plate → cape → knight FG → trees → sun → birds.
            // Canvas coords are source pixels / 1.5, with (0,0) at the 1280×720 centre.

            // Cape crop in source pixels: [0, 265, 460, 783].
            var cape = CreateImage(_mapRoot, "TitleCape", new Vector2(-486.667f, 10.667f), new Vector2(460f / 1.5f, 518f / 1.5f));
            cape.sprite = LoadSprite("title_cape");
            cape.raycastTarget = false;
            Material capeMat = null;
            var capeShader = Shader.Find("UI/TitleCapeFlutter");
            if (capeShader != null)
            {
                capeMat = new Material(capeShader);
                cape.material = capeMat;
            }

            // Knight foreground sits above the fluttering cape (armor + front tabard stay in front).
            // Source crop from title_refined: [287,192]–[636,1069].
            var knight = CreateImage(_mapRoot, "TitleKnight", new Vector2(-332.333f, -60.333f), new Vector2(349f / 1.5f, 877f / 1.5f));
            knight.sprite = LoadSprite("title_knight_fg");
            knight.raycastTarget = false;
            Material knightMat = null;
            var breathShader = Shader.Find("UI/TitleKnightBreath");
            if (breathShader != null)
            {
                knightMat = new Material(breathShader);
                var maskTex = Resources.Load<Texture2D>("Sprites/title_knight_breath_mask");
                if (maskTex != null) knightMat.SetTexture("_MaskTex", maskTex);
                knightMat.SetFloat("_FootUV", 0.2531f);
                knightMat.SetFloat("_Breath", 0f);
                knight.material = knightMat;
            }

            // Right-side trees sway in the wind (source [1520,420]–[1900,1000]).
            var trees = CreateImage(_mapRoot, "TitleTrees", new Vector2(500f, -113.333f), new Vector2(380f / 1.5f, 580f / 1.5f));
            trees.sprite = LoadSprite("title_trees_right");
            trees.raycastTarget = false;
            Material treeMat = null;
            var treeShader = Shader.Find("UI/TitleTreeSway");
            if (treeShader != null)
            {
                treeMat = new Material(treeShader);
                treeMat.SetFloat("_Amp", 18f);
                trees.material = treeMat;
            }

            // Sun shimmer — additive warm glow over the painted sun (source ~973,404).
            var sunHome = new Vector2(8.667f, 90.667f);
            var sunSize = new Vector2(320f / 1.5f, 320f / 1.5f);
            var sun = CreateImage(_mapRoot, "TitleSun", sunHome, sunSize);
            sun.sprite = LoadSprite("title_sun_glow");
            sun.raycastTarget = false;
            Material sunMat = null;
            var sunShader = Shader.Find("UI/TitleSunShimmer");
            if (sunShader != null)
            {
                sunMat = new Material(sunShader);
                sun.material = sunMat;
            }

            // The lettering is baked into the plate. Sample only its bounds for the additive pass.
            Material logoMat = null;
            if (sunShader != null)
            {
                var logo = CreateImage(_mapRoot, "TitleLettering", new Vector2(340, 240), new Vector2(560, 200));
                logo.sprite = LoadSprite("title_bg_plate");
                logo.raycastTarget = false;
                logoMat = new Material(sunShader);
                logoMat.SetFloat("_Logo", 1f);
                logo.material = logoMat;
            }

            var birdNames = new[] { "title_bird_0", "title_bird_1", "title_bird_2" };
            var homes = new[] {
                new Vector2(52, 105),
                new Vector2(75, 96),
                new Vector2(95, 113)
            };
            var sizes = new[] {
                new Vector2(51f / 1.5f, 22f / 1.5f),
                new Vector2(46f / 1.5f, 36f / 1.5f),
                new Vector2(28f / 1.5f, 16f / 1.5f)
            };
            var birds = new Image[3];
            for (int i = 0; i < 3; i++)
            {
                var img = CreateImage(_mapRoot, "TitleBird_" + i, homes[i], sizes[i]);
                img.sprite = LoadSprite(birdNames[i]);
                img.raycastTarget = false;
                birds[i] = img;
            }

            var motion = cape.gameObject.AddComponent<TitleBackgroundMotion>();
            motion.Bind(
                capeMat, treeMat, sunMat, knightMat, sun.rectTransform, sunHome, sunSize,
                birds, homes, logoMat);
        }


        void TitleMenu(int index, float x, float y, float w, float h, float phase, UnityEngine.Events.UnityAction action)
        {
            var button = CreateButton(_mapRoot, "", new Vector2(x, y), new Vector2(w, h), index == 4 ? action : Navigate(action));
            button.image.color = Color.clear;
            button.transition = Selectable.Transition.None;
            button.gameObject.name = "TitleBtn_" + index;

            // Glow sprite includes 48 source pixels of padding on every side (source is 1.5x the 1280x720 canvas).
            const float glowPad = 48f / 1.5f;
            var glow = CreateImage(button.transform, "Glow", Vector2.zero, new Vector2(w + glowPad * 2f, h + glowPad * 2f));
            glow.sprite = LoadSprite("title_btn_glow_" + index);
            glow.raycastTarget = false;
            var glowGroup = glow.gameObject.AddComponent<CanvasGroup>();
            glowGroup.alpha = 0f;
            glowGroup.blocksRaycasts = false;

            var art = CreateImage(button.transform, "Art", Vector2.zero, new Vector2(w, h));
            art.sprite = LoadSprite("title_btn_" + index);
            art.raycastTarget = false;

            var motion = button.gameObject.AddComponent<TitleButtonMotion>();
            motion.Bind(glowGroup, glow.rectTransform, phase);
        }

        [System.Serializable]
        public class Checkpoint
        {
            public PlayerProgress player;
            public MapGenerator map;
            public int node;
        }

        int slot;
        static string LastSlotKey => Application.isBatchMode ? "mumei.test.lastSlot" : "lastSlot";
        static string Key(int index) => (Application.isBatchMode ? "mumei.test." : "mumei.run.v1.") + index;

        void Panel(string heading)
        {
            ClearTemp(_mapRoot);
            TripoProtagonistPreview.CreateVista(StageSurface("PanelBg",.26f),StageKind.Keep);
            var panel = CreateImage(_mapRoot, "Panel", Vector2.zero, new Vector2(940, 610));
            OrnatePanel(panel, "parchment");
            var headingText = CreateText(_mapRoot, "Heading", 30, TextAnchor.MiddleCenter, new Vector2(0, 245), new Vector2(900, 60), heading);
            StyleParchmentLabel(headingText, true);
            QueueRichPage();
            Option("回標題", -246, ShowTitle);
        }

        void Option(string label, float y, UnityEngine.Events.UnityAction action)
        {
            CreateButton(_mapRoot, label, new Vector2(0,y), new Vector2(410,56), action);
        }

        void Slots(bool create) => SlotPage(create, ShowTitle);

        void SlotPage(bool create, UnityEngine.Events.UnityAction back)
        {
            Page(2, back);
            var title = Caption(create ? "選擇新旅途存檔" : "載入遊戲", 320, 36, 240);
            StyleParchmentLabel(title, true);
            title.fontSize = 28;
            var hint = Caption(create ? "選擇已有卷宗，出發前會再確認覆蓋" : "選擇已有卷宗，從上次停留處繼續", 320, 311, 400, true);
            StyleParchmentLabel(hint);
            for (int i = 1; i <= 4; i++)
            {
                int index = i;
                bool used = PlayerPrefs.HasKey(Key(index));
                var save = used ? JsonUtility.FromJson<Checkpoint>(PlayerPrefs.GetString(Key(index))) : null;
                int y = 90 + (i - 1) * 61;
                string detail = used ? $"{save.player.HeroNameZh}　　第 {save.player.CurrentAct} 區　　{save.player.Turns} 回合" : create ? "空白　·　開始新旅途" : "空白　·　尚未存檔";
                var row = Tab($"卷宗 {index}　　　" + detail,320,y,406,49,used,Navigate(() =>
                {
                    if (!create) { LoadRun(index); return; }
                    slot = index;
                    if (!used) { CreatePrisoner(); return; }
                    Panel($"卷宗 {index}　·　出發時會覆蓋原有旅途");
                    Option("確認新旅途", 40, Navigate(CreatePrisoner));
                    Option("返回選擇卷宗", -40, Navigate(() => Slots(true)));
                }));
                if (used) Portrait(save.player,143,y,42);
                row.interactable = create || used;
            }
            QueueRichPage();
        }

        void LoadRun(int index)
        {
            if (!PlayerPrefs.HasKey(Key(index)))
            {
                Panel("未有存檔");
                Option("選擇其他卷宗", 0, Navigate(() => Slots(false)));
                return;
            }
            var save = JsonUtility.FromJson<Checkpoint>(PlayerPrefs.GetString(Key(index)));
            slot = index;
            _progress = save.player;
            _progress.ArrangeInventory();
            _progress.Portrait = _progress.Portrait.Replace("char_v16_","ashen_");
            _map = save.map;
            _currentNodeId = save.node;
            ShowMap();
        }

        void ShowHelp()
        {
            if (_mapRoot.Find("FieldGuide")) return;
            var guide = Dialog("FieldGuide","旅途指南",new Vector2(820,430));
            const string instructions =
                "【戰鬥】每回合可重擲一次，只會重擲未鎖定的骰子。\n" +
                "面向重要：正擊×1、側擊×1.35、背擊×1.75。\n" +
                "【探索】事件要求特定行動面，成功有獎，失敗受傷或戰鬥。\n" +
                "【裝備】戰鬥與寶箱取得，改變骰面與數值。";
            var body = CreateText(guide,"Instructions",21,TextAnchor.MiddleLeft,
                Vector2.zero,new Vector2(696,220),instructions);
            body.lineSpacing = 1.6f;
            body.color = CreamText;
            CreateButton(guide,"返回",new Vector2(0,-155),new Vector2(222,50),
                () => Destroy(guide.parent.gameObject));
        }

        void StartRun()
        {
            slot = 0;
            for (int i = 1; i <= 4; i++)
                if (!PlayerPrefs.HasKey(Key(i))) { slot = i; break; }
            if (slot == 0) { Slots(true); return; }
            CreatePrisoner();
        }

        void CreatePrisoner()
        {
            _progress = new PlayerProgress { Birth = -1, Youth = -1, Motive = -1 };
            _progress.Weapon = EquipmentItem.Fist();
            crest = 0;
            Identity();
        }

        void Depart(string banner)
        {
            _progress.Banner = banner;
            _progress.Emblem = crest;
            if (string.IsNullOrWhiteSpace(_progress.HeroNameZh)) _progress.HeroNameZh = PlayerProgress.DefaultName;
            NextRegion();
        }

        void NextRegion(string news = "")
        {
            overview = false;
            _map = new MapGenerator { News = news, Revive = _progress.CurrentAct > 1 ? _map.Revive : 0 };
            _map.GenerateIsland();
            _currentNodeId = _map.StartId;
            ShowMap();
        }

        void ShowMap()
        {
            fightingHero = fightingMerchant = false;
            _phase = GamePhase.Map;
            ClearTemp(_mapRoot);
            ClearTemp(_combatRoot);
            ClearTemp(_eventRoot);
            ClearTemp(_diceRoot);
            if (!_map.PaintedIsland) SetBg(_map.Island ? "atlas_" + _progress.CurrentAct : "bg_map");
            else { _bgImage.sprite = null; _bgImage.color = new Color(.04f,.07f,.1f); }
            SetDefaultHudVisible(false);

            // mark availability
            foreach (var n in _map.Nodes)
            {
                n.Available = false;
                n.Reachable = (_map.Island && n.Reachable) || n.Cleared || n.Id == _currentNodeId;
            }
            var cur = GetNode(_currentNodeId);
            if (cur != null)
            {
                foreach (var nid in cur.NextIds)
                {
                    var next = GetNode(nid);
                    if (cur.Cleared && next != null && (_map.Island || !next.Cleared))
                        next.Available = next.Reachable = true;
                }
                // if current not cleared, it is the one to enter
                if (!cur.Cleared) cur.Available = true;
            }

            // painted map scene (v2): medallions, dotted routes, samurai, parchment scroll
            if (_map.PaintedIsland) DrawWorld();
            else if (_map.Island) DrawIsland();
            else PaintedMapView.Build(_mapRoot, _map.Nodes, _currentNodeId, _progress, LoadSprite, OnClickNode);
            CreateButton(_mapRoot, "行囊", new Vector2(-490, -305), new Vector2(180, 48), ShowBag);
            if (FirstKitAvailable)
                CreateText(_mapRoot,"KitNotice",15,TextAnchor.MiddleCenter,new Vector2(-490,-264),
                    new Vector2(200,28),"行囊有遺物可領取").color = GoldText;
            SaveMapCheckpoint();
            var menu = CreateButton(_mapRoot, "設定", new Vector2(580,-305), Vector2.one * 52, MapMenu);
            menu.transform.Find("Label").gameObject.SetActive(false);
            Frame(menu.image, "slate");
            for (int i = -1; i <= 1; i++)
            {
                StatusImage(menu.transform, "Track", new Vector2(0, i * 8), new Vector2(26, 2), "ui_status_white", GoldText);
                StatusImage(menu.transform, "Knob", new Vector2(i == 0 ? 6 : -6, i * 8), Vector2.one * 8, "ui_status_diamond", Color.white);
            }
            RestorePreviousMapChrome();
            ResetRichMotion();
        }

        void MapMenu()
        {
            if (_mapRoot.Find("MapMenu")) return;
            var shade = CreateImage(_mapRoot, "MapMenu", Vector2.zero, new Vector2(1280, 720));
            shade.color = new Color(.016f, .031f, .063f, .235f);
            var card = CreateImage(shade.transform, "Dialog", new Vector2(463, -109), new Vector2(260, 306));
            var panel = card.transform;
            Plate(card,Surface.Glass);
            CreateText(panel,"Heading",21,TextAnchor.MiddleCenter,new Vector2(0,118),new Vector2(154,36),"遊 戲 選 單").color = GoldText;
            StatusImage(panel,"Rule",new Vector2(0,88),new Vector2(218,1),"ui_status_white",GoldText);
            void Close() => Destroy(panel.parent.gameObject);
            Button Row(string label, int index, UnityEngine.Events.UnityAction action)
            {
                var button = CreateButton(panel,label,new Vector2(0,50-index*55),new Vector2(225,46),action);
                button.image.sprite = ExpeditionPlate(index == 3 ? Surface.Warning : Surface.Row);
                button.image.pixelsPerUnitMultiplier = 1;
                var text = button.GetComponentInChildren<Text>();
                text.fontSize = 18;
                text.color = new Color(.965f,.918f,.824f);
                void Stroke(float x,float y,float w,float h,float angle = 0)
                {
                    var line = StatusImage(button.transform,"Icon",new Vector2(x-82,y),new Vector2(w,h),"ui_status_white",GoldText);
                    line.rectTransform.localRotation = Quaternion.Euler(0,0,angle);
                }
                if (index == 0)
                {
                    for (int i=-1;i<=1;i++) { Stroke(0,i*7,24,2); Stroke(i==0?5:-5,i*7,6,6); }
                }
                else if (index == 3)
                {
                    Stroke(-11,0,2,26); Stroke(-5,12,13,2); Stroke(-5,-12,13,2);
                    Stroke(5,0,18,2); Stroke(10,4,12,2,-45); Stroke(10,-4,12,2,45);
                }
                else
                {
                    int sign = index == 1 ? -1 : 1;
                    Stroke(0,-12,26,2); Stroke(-12,-9,2,8); Stroke(12,-9,2,8);
                    Stroke(0,3,2,19); Stroke(-4,3+sign*5,12,2,45*sign); Stroke(4,3+sign*5,12,2,-45*sign);
                }
                return button;
            }
            Row("設定", 0, Navigate(() => SettingsPage(ShowMap)));
            var save = Row("儲存遊戲", 1, SaveMapCheckpoint);
            save.onClick.AddListener(() =>
            {
                save.GetComponentInChildren<Text>().text = $"已儲存 · 卷宗 {slot}";
                save.interactable = false;
            });
            Row("載入遊戲", 2, Navigate(() => SlotPage(false, ShowMap)));
            Row("退出遊戲", 3, ConfirmExit);
            var close = CreateButton(panel, "×", new Vector2(101, 120), Vector2.one * 40, Close);
            close.image.color = Color.clear;
            close.GetComponentInChildren<Text>().color = GoldText;
            RevealPopup(card, shade);
        }

        void SaveMapCheckpoint()
        {
            PlayerPrefs.SetString(Key(slot), JsonUtility.ToJson(new Checkpoint
                { player = _progress, map = _map, node = _currentNodeId }));
            PlayerPrefs.SetInt(LastSlotKey, slot);
            PlayerPrefs.Save();
        }

        void RevealPopup(Image panel, Image shade = null)
        {
            StartCoroutine(FinishPopup(panel.transform));
            if (PlayerPrefs.GetInt("mumei.motion", 1) == 0) return;
            var root = shade ? shade : panel;
            var group = root.GetComponent<CanvasGroup>();
            if (!group) group = root.gameObject.AddComponent<CanvasGroup>();
            StartCoroutine(Reveal());

            System.Collections.IEnumerator Reveal()
            {
                var rect = panel.rectTransform;
                var scale = rect.localScale;
                for (float t = 0; rect && group; t += Time.unscaledDeltaTime / .22f)
                {
                    float ease = 1f - Mathf.Pow(1f - Mathf.Clamp01(t), 3f);
                    group.alpha = ease;
                    rect.localScale = scale * Mathf.Lerp(.95f, 1f, ease);
                    if (t >= 1f) yield break;
                    yield return null;
                }
            }
        }

        Transform Dialog(string name, string title, Vector2 size)
        {
            var shade = CreateImage(_mapRoot, name, Vector2.zero, new Vector2(1280, 720));
            shade.color = new Color(.015f, .018f, .035f, .78f);
            var panel = CreateImage(shade.transform, "Dialog", Vector2.zero, size);
            OrnatePanel(panel);
            RevealPopup(panel, shade);
            StyleParchmentLabel(CreateText(panel.transform, "Heading", 32, TextAnchor.MiddleCenter,
                new Vector2(0, size.y / 2 - 65), new Vector2(size.x - 80, 60), title), true);
            return panel.transform;
        }

        void ConfirmExit()
        {
            var panel = Dialog("ExitConfirmation", "確定退出遊戲？", new Vector2(560, 260));
            CreateButton(panel, "取消", new Vector2(-110, -46), new Vector2(190, 56), () => Destroy(panel.parent.gameObject));
            CreateButton(panel, "確認退出", new Vector2(110, -46), new Vector2(190, 56), () =>
            {
                PlayerPrefs.Save();
#if UNITY_EDITOR
                UnityEditor.EditorApplication.isPlaying = false;
#else
                Application.Quit();
#endif
            });
        }

        void RestorePreviousMapChrome()
        {
            var slate = LoadSprite("ui_slate_map");
            var brass = LoadSprite("ui_brass_map");
            foreach (var img in _mapRoot.GetComponentsInChildren<Image>(true))
            {
                if (img.sprite == null) continue;
                if (img.sprite.name == "ui_slate" && slate != null) img.sprite = slate;
                else if (img.sprite.name == "ui_brass" && brass != null) img.sprite = brass;
            }
            var light = new Color(0.95f, 0.92f, 0.85f);
            foreach (var btn in _mapRoot.GetComponentsInChildren<Button>(true))
            {
                var text = btn.GetComponentInChildren<Text>();
                if (text == null) continue;
                if (Mathf.Abs(text.color.r - Ink.r) < 0.02f && Mathf.Abs(text.color.g - Ink.g) < 0.02f && Mathf.Abs(text.color.b - Ink.b) < 0.02f)
                {
                    text.color = light;
                    var outline = text.GetComponent<Outline>();
                    if (outline != null) outline.enabled = true;
                }
            }
        }

        bool overview;
        RectTransform pennant;
        RectTransform mapScenery;
        RectTransform mapFog;
        float mapZoom;

        System.Collections.IEnumerator Travel(int destination)
        {
            var island = _map;
            var steps = island.StepsTo(destination);
            var controls = _mapRoot.GetComponent<CanvasGroup>();
            controls.interactable = false;
            try
            {
                while (_map == island && _phase == GamePhase.Map && _currentNodeId != destination)
                {
                    var from = island.Nodes[_currentNodeId];
                    int next = from.NextIds.FindIndex(id => steps[id] == steps[from.Id]-1);
                    if (next < 0) { Toast("路線不通"); yield break; }
                    var to = island.Nodes[from.NextIds[next]];
                    if (!to.Available) yield break;
                    Vector2 LegacyPoint(MapNode n) => new Vector2((n.Column - 2) * 191 + 22*Mathf.Sin(n.Id*4.3f), (2 - n.Row) * 103 + 9*Mathf.Cos(n.Id*3.1f));
                    var delta = island.PaintedIsland ? new Vector2(to.Column-from.Column,to.Row-from.Row)*mapZoom
                        : LegacyPoint(to) - LegacyPoint(from);
                    pennant.SetParent(_mapRoot,true);
                    var runner = pennant.GetComponentInChildren<TripoProtagonistPreview>();
                    if (runner) runner.PlayMove(PlayerMove.Running);
                    bool follow = island.PaintedIsland && !overview;
                    var moving = follow ? mapScenery : pennant;
                    if (follow) delta = -delta;
                    var origin = moving.anchoredPosition;
                    for (float t=0;t<1;t+=Time.unscaledDeltaTime/.42f)
                    {
                        if (!pennant || _map != island || _phase != GamePhase.Map) yield break;
                        moving.anchoredPosition = origin + delta*Mathf.SmoothStep(0,1,t);
                        if (follow) mapFog.anchoredPosition = -moving.anchoredPosition;
                        yield return null;
                    }
                    if (!pennant || _map != island || _phase != GamePhase.Map) yield break;
                    moving.anchoredPosition = origin + delta;
                    if (runner) runner.PlayMove(PlayerMove.Idle);
                    if (follow) mapFog.anchoredPosition = -moving.anchoredPosition;
                    if (!to.Cleared)
                    {
                        if (PlayerPrefs.GetInt("mumei.motion",1) != 0)
                            yield return FadePage(() => OnClickNode(to.Id));
                        else OnClickNode(to.Id);
                        yield break;
                    }
                    OnClickNode(to.Id);
                    if (_map != island || _phase != GamePhase.Map) yield break;
                    yield return null;
                }
            }
            finally { if (controls) controls.interactable = true; }
        }

        void DrawWorld()
        {
            var here = _map.Nodes[_currentNodeId];
            float width = overview ? 28 : 38;
            var flagOffset = new Vector2(width*.5f,width*.2f);
            float zoom = overview ? .25f : .6f;
            mapZoom = zoom;
            Vector2 Point(MapNode n) => new Vector2(n.Column,n.Row)*zoom;
            var focus = overview ? Vector2.zero : Point(here) + Vector2.up*width + flagOffset;
            Vector2 At(MapNode n) => Point(n)-focus;
            mapScenery = new GameObject("MapScenery", typeof(RectTransform)).GetComponent<RectTransform>();
            mapScenery.SetParent(_mapRoot,false);
            mapScenery.sizeDelta = new Vector2(1280,720);
            var terrain = CreateImage(mapScenery,"Island",-focus,Vector2.one*3440*zoom);
            terrain.sprite = LoadSprite("world_island");
            terrain.color = _progress.CurrentAct == 1 ? Color.white : _progress.CurrentAct == 2
                ? new Color(.72f,.83f,1) : new Color(1,.69f,.54f);
            var fog = CreateImage(mapScenery,"Fog",overview ? At(here) : Vector2.zero,new Vector2(1280,720)*(zoom/.56f));
            mapFog = fog.rectTransform;
            fog.raycastTarget = false;
            if (overview)
            {
                fog.rectTransform.sizeDelta = new Vector2(1920,1280);
                fog.sprite = LoadSprite("overview_fog");
            }
            else fog.sprite = LoadSprite("world_fog");
            bool spotted = _map.Hunter >= 0 && _map.InSight(here.Id,_map.Hunter);
            var trails = new GameObject("Routes",typeof(RectTransform),typeof(CanvasRenderer)).AddComponent<WorldTrails>();
            trails.transform.SetParent(mapScenery,false);
            trails.rectTransform.anchoredPosition = Vector2.zero;
            trails.rectTransform.sizeDelta = new Vector2(1280,720);
            trails.raycastTarget = false;
            foreach (var n in _map.Nodes)
            {
                if (_map.InSight(here.Id,n.Id)) n.Reachable = true;
                foreach (int id in n.NextIds)
                {
                    if (id < n.Id) continue;
                    var start = At(n);
                    var end = At(_map.Nodes[id]);
                    if (Mathf.Min(start.x,end.x)>640 || Mathf.Max(start.x,end.x)<-640 ||
                        Mathf.Min(start.y,end.y)>360 || Mathf.Max(start.y,end.y)<-360) continue;
                    bool active = n == here || id == here.Id;
                    if (!active)
                    {
                        trails.AddRoute(start,end);
                        continue;
                    }
                    float length = Vector2.Distance(start,end);
                    for (float distance=overview ? 9 : 20;distance<length-(overview ? 9 : 18);distance+=overview ? 6 : 9)
                    {
                        var dot = CreateImage(mapScenery,"Trail",Vector2.Lerp(start,end,distance/length),Vector2.one*5);
                        dot.color = Color.white;
                        dot.raycastTarget = false;
                    }
                }
            }
            foreach (var n in _map.Nodes)
            {
                var pos = At(n);
                if (!n.Available && (Mathf.Abs(pos.x)>607 || Mathf.Abs(pos.y)>239)) continue;
                bool boss = spotted && n.Id == _map.Hunter;
                bool hero = _map.Revive == 0 && n.Id == _map.Hero && _map.InSight(here.Id,n.Id);
                string label = boss ? (_progress.CurrentAct==3 ? "魔王" : "世界頭目") :
                    n==here ? "目前位置" : !n.Reachable ? "" : n.Cleared ? "· 已探索" : n.TitleZh;
                if (hero) label += " 勇者";
                if (!overview && (boss || n.Available || n==here))
                {
                    var glow = CreateImage(mapScenery,"Beacon",pos,Vector2.one*(boss ? 105 : 81));
                    glow.sprite = LoadSprite("world_halo");
                    glow.color = boss ? new Color(1,.12f,.04f) : n==here ? new Color(.55f,.85f,1) : Color.white;
                    glow.raycastTarget = false;
                }
                string icon = boss ? "boss_dragon_close" : !n.Reachable ? "unknown" :
                    n.Id==_map.StartId ? "start" : n.Type.ToString().ToLowerInvariant();
                var button = CreateButton(mapScenery,label,pos,Vector2.one*(overview ? 30 : boss ? 72 : 64),()=>
                {
                    if (n==here) OnClickNode(n.Id);
                    else if (overview || n.Available) StartCoroutine(Travel(n.Id));
                });
                button.image.type = Image.Type.Simple;
                button.image.sprite = LoadSprite("world_badge_"+icon);
                button.image.preserveAspect = true;
                button.interactable = n.Available || (overview && here.Cleared && n!=here);
                if (!n.Available && n!=here) button.name = "Destination_"+n.Id;
                if (!n.Available) button.transition = Selectable.Transition.None;
                button.image.color = n.Reachable ? Color.white : new Color(.75f,.78f,.84f,.7f);
                var text = button.GetComponentInChildren<Text>();
                text.enabled = !overview;
                text.rectTransform.sizeDelta = new Vector2(136,24);
                text.rectTransform.anchoredPosition = new Vector2(0,-41);
                text.fontSize = 15;
                text.fontStyle = FontStyle.Bold;
                if (boss) text.color = new Color(1,.54f,.35f);
            }
            var pole = CreateImage(_mapRoot,"Pennant",At(here)+Vector2.up*width,new Vector2(3,width*2));
            pole.color = new Color(1,.8f,.43f);
            pole.raycastTarget = false;
            pennant = pole.rectTransform;
            DrawStandard(pennant, flagOffset,width);
            TripoProtagonistPreview.CreateBodyPreview(pennant, _progress, new Vector2(-width*.55f,-width), width*2);
            void Plaque(string key, float x, float width)
            {
                var plate = StatusImage(_mapRoot,key,new Vector2(x,321),new Vector2(width,58),"ui_card_panel",Color.white);
                plate.type = Image.Type.Sliced;
                foreach (int edge in new[] { -1, 1 })
                    StatusImage(plate.transform,"Finial",new Vector2(edge*(width/2-12),0),Vector2.one*12,"ui_status_diamond",Color.white);
            }
            Plaque("RegionPlate",-442,366);
            Plaque("ThreatPlate",-75,258);
            Plaque("PartyPlate",371,508);
            DrawCondition(_mapRoot, "MapBody", new Vector2(546, 202), _progress.BodyWounds, _progress.MissingLimbs, true);
            string warning = spotted ? "頭目進入視野！" : _map.Day<8 ? $"頭目倒數　{8-_map.Day}" : "頭目正在追蹤";
            Text Stat(string key, string name, float x, float span, string value)
            {
                var icon = CreateImage(_mapRoot,"Icon_"+key,new Vector2(x+17,321),Vector2.one*34);
                icon.sprite = LoadSprite("journey_"+key);
                icon.raycastTarget = false;
                var label = CreateText(_mapRoot,name,18,TextAnchor.MiddleLeft,new Vector2(x+20+span/2,321),new Vector2(span-40,40),value);
                label.resizeTextForBestFit = true;
                label.resizeTextMinSize = 12;
                label.resizeTextMaxSize = 18;
                return label;
            }
            Stat("region","Region",-600,176,RegionName).color = GoldText;
            Stat("explore","Turns",-420,140,$"第 {_map.Day} 回合");
            var status = Stat("boss","Warning",-172,206,warning);
            status.color = spotted || _map.Day >= 8 ? new Color(1,.49f,.34f) : GoldText;
            Stat("hp","Vitals",145,176,$"生命 {_progress.Hp}/{_progress.MaxHp}");
            Stat("gold","Gold",326,130,$"金 {_progress.Gold}").color = GoldText;
            Stat("credit","Credit",460,145,$"信用 {_progress.Credit}").color =
                _progress.Credit < 30 ? new Color(1,.49f,.34f) : StatusCream;
            var heroState = _map.Revive>0 ? $"勇者復活：{_map.Revive}" : _progress.Credit<30 ? "勇者追殺中" :
                _map.Hunter<0 ? "勇者探索中" : _progress.CurrentAct==3 ? "勇者守望中" : "勇者正追擊頭目";
            int explored = _map.Nodes.FindAll(node => node.Cleared).Count;
            float fraction = (float)explored / _map.Nodes.Count;
            var scale = CreateButton(_mapRoot,overview ? "近景" : "全島",new Vector2(-318,-305),new Vector2(130,48),()=>
            {
                overview = !overview;
                ShowMap();
            });
            scale.name = "MapScale";
            var meter = StatusImage(scale.transform,"SurveyTrack",new Vector2(0,43),new Vector2(126,32),"ui_card_panel",Color.white);
            meter.type = Image.Type.Sliced;
            var progress = StatusImage(meter.transform,"SurveyFill",new Vector2(-56,-12),new Vector2(112*fraction,3),"ui_status_white",GoldText);
            progress.rectTransform.pivot = new Vector2(0,.5f);
            CreateText(meter.transform,"Survey",16,TextAnchor.MiddleCenter,new Vector2(0,2),new Vector2(122,26),
                $"探索率 {fraction*100:0.#}%").raycastTarget = false;
            Frame(CreateImage(_mapRoot,"MapHint",new Vector2(55,-305),new Vector2(590,48)),"slate");
            CreateText(_mapRoot,"HeroState",17,TextAnchor.MiddleCenter,new Vector2(-148,-305),new Vector2(174,42),heroState).color = GoldText;
            StatusImage(_mapRoot,"NewsDivider",new Vector2(-55,-305),Vector2.one*12,"ui_status_diamond",Color.white);
            var news = CreateText(_mapRoot,"News",17,TextAnchor.MiddleCenter,new Vector2(145,-305),new Vector2(380,42),
                !string.IsNullOrEmpty(_map.News) ? _map.News : overview ? "點盾徽自動行軍，每站一回合" : "點相鄰盾徽移動，每步一回合");
            news.resizeTextForBestFit = true;
            news.resizeTextMinSize = 13;
            news.resizeTextMaxSize = 17;
        }

        void DrawIsland()
        {
            Vector2 At(MapNode n) => new Vector2((n.Column - 2) * 191 + 22*Mathf.Sin(n.Id*4.3f), (2 - n.Row) * 103 + 9*Mathf.Cos(n.Id*3.1f));
            CreateImage(_mapRoot, "Mist", Vector2.zero, new Vector2(1280,720)).color = new Color(.03f,.04f,.06f,.23f);
            foreach (var n in _map.Nodes)
            foreach (int id in n.NextIds)
            {
                if (id < n.Id) continue;
                var other = GetNode(id);
                var delta = At(other)-At(n);
                bool active = n.Id == _currentNodeId || id == _currentNodeId;
                var path = CreateImage(_mapRoot, "Trail", (At(n)+At(other))/2, new Vector2(delta.magnitude,active ? 4 : 2));
                path.rectTransform.localRotation = Quaternion.Euler(0,0,Mathf.Atan2(delta.y,delta.x)*Mathf.Rad2Deg);
                path.color = active ? new Color(1,.86f,.46f) : new Color(.85f,.79f,.64f,.52f);
            }
            foreach (var n in _map.Nodes)
            {
                string label = n.Id == _currentNodeId ? "所在" : n.Cleared ? "·" : n.Reachable ? n.TitleZh : "？";
                if (n.Id == _map.Hero && _map.Revive == 0) label += "\n勇者";
                if (n.Id == _map.Hunter) label = _progress.CurrentAct == 3 ? "魔王" : "世界頭目";
                var b = CreateButton(_mapRoot, label, At(n), new Vector2(146,70), () =>
                {
                    if (n.Id == _currentNodeId) OnClickNode(n.Id);
                    else StartCoroutine(Travel(n.Id));
                });
                b.interactable = n.Available;
                Frame(b.image,n.Id == _map.Hunter ? "wine" : n.Available ? "brass" : "slate");
                if (n.Id != _currentNodeId && n.Id != _map.Hunter && (n.Cleared || !n.Reachable) && !label.Contains("勇者"))
                {
                    b.image.type = Image.Type.Simple;
                    b.image.sprite = LoadSprite("waypoint");
                    b.image.rectTransform.sizeDelta = Vector2.one * (n.Available ? 60 : 46);
                    var marker = b.GetComponentInChildren<Text>();
                    marker.text = n.Cleared ? "✓" : "？";
                    marker.fontSize = 24;
                }
                if (!n.Available) b.transition = Selectable.Transition.None;
                if (!n.Reachable && n.Id != _map.Hunter) b.image.color = new Color(.76f,.8f,.88f,.75f);
                if (n.Id == _currentNodeId)
                {
                    b.transition = Selectable.Transition.None;
                    Frame(b.image,"wine");
                    DrawStandard(b.transform,new Vector2(50,0),30);
                    pennant = (RectTransform)b.transform.Find("Standard");
                    TripoProtagonistPreview.CreateBodyPreview(pennant, _progress, new Vector2(-30,-24), 60);
                }
                else if (n.Reachable && !n.Cleared && n.Id != _map.Hunter)
                {
                    var icon = CreateImage(b.transform,"Site",new Vector2(-54,0),new Vector2(38,38));
                    icon.sprite = LoadSprite(PaintedMapView.NodeSpriteName(n.Type));
                    icon.raycastTarget = false;
                    var text = b.GetComponentInChildren<Text>();
                    text.rectTransform.anchoredPosition = new Vector2(16,0);
                    text.rectTransform.sizeDelta = new Vector2(112,70);
                    text.fontSize = 17;
                }
            }
            string hero = _map.Revive > 0 ? $"復活倒數 {_map.Revive}" : _progress.Credit < 30 ? "追殺" : _map.Hunter < 0 ? "探索" : _progress.CurrentAct == 3 ? "守望" : "狩獵";
            Frame(CreateImage(_mapRoot,"JourneyFrame",new Vector2(0,305),new Vector2(1140,60)),"slate");
            CreateText(_mapRoot,"Journey",21,TextAnchor.MiddleCenter,new Vector2(0,305),new Vector2(1120,55),
                $"{RegionName}　｜　{_progress.Banner}　HP {_progress.Hp}/{_progress.MaxHp}　金 {_progress.Gold}　信用 {_progress.Credit}　勇者：{hero}　島上第 {_map.Day} 回合　總步數 {_progress.Turns}");
            CreateText(_mapRoot,"News",19,TextAnchor.MiddleCenter,new Vector2(0,-305),new Vector2(680,58),
                !string.IsNullOrEmpty(_map.News) ? _map.News : _map.Day < 8 ? $"距離頭目降臨：{8-_map.Day} 步" : "沿相連路線迎擊頭目");
        }

        /// <summary>The default title/status/hint/log texts are hidden on the painted map, which draws its own.</summary>
        void SetDefaultHudVisible(bool visible)
        {
            if (_titleText != null) _titleText.gameObject.SetActive(visible);
            if (_statusText != null) _statusText.gameObject.SetActive(visible);
            if (_hintText != null) _hintText.gameObject.SetActive(visible);
            if (_logText != null) _logText.gameObject.SetActive(visible);
        }

        static string NodeLabel(NodeType t)
        {
            switch (t)
            {
                case NodeType.Battle: return "戰";
                case NodeType.Elite: return "精";
                case NodeType.Chest: return "箱";
                case NodeType.Shop: return "店";
                case NodeType.Rest: return "息";
                case NodeType.Event: return "探";
                case NodeType.Boss: return "王";
                default: return "?";
            }
        }

        static Color ColorFor(NodeType t)
        {
            switch (t)
            {
                case NodeType.Battle: return new Color(0.65f, 0.25f, 0.25f, 0.95f);
                case NodeType.Elite: return new Color(0.55f, 0.25f, 0.7f, 0.95f);
                case NodeType.Chest: return new Color(0.7f, 0.55f, 0.2f, 0.95f);
                case NodeType.Shop: return new Color(0.25f, 0.45f, 0.7f, 0.95f);
                case NodeType.Rest: return new Color(0.25f, 0.55f, 0.4f, 0.95f);
                case NodeType.Event: return new Color(0.7f, 0.4f, 0.2f, 0.95f);
                case NodeType.Boss: return new Color(0.8f, 0.15f, 0.15f, 0.95f);
                default: return Color.gray;
            }
        }

        MapNode GetNode(int id)
        {
            foreach (var n in _map.Nodes) if (n.Id == id) return n;
            return null;
        }

        void OnClickNode(int id)
        {
            var n = GetNode(id);
            if (n == null || !n.Available) return;
            if (_map.Island && id != _currentNodeId)
            {
                _map.Advance(_progress, id);
                _currentNodeId = id;
                if (_map.Day >= 8 && _map.Hunter < 0)
                {
                    _progress.CurrentAct++;
                    _progress.Heal(_progress.MaxHp);
                    NextRegion("勇者擊敗世界頭目，已渡海至下一島");
                    return;
                }
                if (_map.Hunter == id) { StartCombat(false, true, "bg_mountain"); return; }
                if (_map.Hero == id && _map.Revive == 0 && _progress.Credit < 30)
                {
                    fightingHero = true;
                    StartCombat(true, false, "bg_ruins");
                    return;
                }
                if (n.Cleared) { ShowMap(); return; }
            }
            else if (id != _currentNodeId) _progress.Turns++;
            _currentNodeId = id;
            EnterNode(n);
        }

        void EnterNode(MapNode n)
        {
            switch (n.Type)
            {
                case NodeType.Battle:
                    StartCombat(false, false, "bg_forest");
                    break;
                case NodeType.Elite:
                    StartCombat(true, false, "bg_ruins");
                    break;
                case NodeType.Boss:
                    StartCombat(false, true, "bg_mountain");
                    break;
                case NodeType.Chest:
                    DoChest(n);
                    break;
                case NodeType.Rest:
                    DoRest(n);
                    break;
                case NodeType.Shop:
                    MeetMerchant(n);
                    break;
                case NodeType.Event:
                    StartEvent(n);
                    break;
            }
        }
        #endregion

        #region Simple nodes
        void CompleteNode(MapNode n)
        {
            n.Cleared = true;
            if (n.Type == NodeType.Boss || (_map.Island && _map.Hunter == n.Id))
            {
                if (_progress.CurrentAct < 3)
                {
                    _progress.CurrentAct++;
                    _progress.Heal(_progress.MaxHp);
                    NextRegion();
                    return;
                }
                _phase = GamePhase.Victory;
                SetDefaultHudVisible(false);
                ClearTemp(_combatRoot);
                ParchmentScene("銘兵歸還", new Vector2(940, 520));
                var winBody = CreateText(_mapRoot, "WinBody", 20, TextAnchor.MiddleCenter, new Vector2(0, 40), new Vector2(820, 120),
                    $"吞兵王倒下，萬千銘兵重歸故主。世人只記得那面「{_progress.Banner}」旗。");
                StyleParchmentLabel(winBody);
                JourneySummary(-65);
                StyleParchmentButton(CreateButton(_mapRoot, "回標題", new Vector2(0, -160), new Vector2(260, 56), ShowTitle), "crimson");
                QueueRichPage();
                return;
            }
            ShowMap();
        }

        void DoChest(MapNode n)
        {
            var loot = EquipmentCatalog.RandomChestLoot(_progress.NodesCleared > 3);
            _progress.AddToPack(loot, !loot.IsConsumable);
            NodeResult(n,"打開寶箱","取得【" + loot.NameZh + "】\n" + loot.DescriptionZh,"world_badge_chest");
        }

        void DoRest(MapNode n)
        {
            int heal = Mathf.Max(8, _progress.MaxHp / 3);
            int before = _progress.Hp;
            _progress.Heal(heal);
            System.Array.Clear(_progress.BodyWounds, 0, FighterActor.PartCount);
            NodeResult(n,"篝火旁的小憩",$"生命 +{_progress.Hp-before}　　{_progress.Hp}/{_progress.MaxHp}\n" +
                (_progress.MissingLimbs == 0 ? "傷勢已復原。" : "傷勢已復原。斷肢仍需再生藥。"),"world_badge_rest");
        }

        void NodeResult(MapNode n,string heading,string detail,string icon)
        {
            ClearTemp(_mapRoot);
            SetDefaultHudVisible(false);
            var scene = StageSurface("NodeScene");
            var visitor = TripoProtagonistPreview.CreateBodyPreview(scene.transform,_progress,new Vector2(-406,-193),398);
            visitor.SetStage(scene,n.Type == NodeType.Rest ? StageKind.Camp : StageKind.Treasure);
            visitor.RunIn(PlayerMove.Idle);
            var panel = Dialog("NodeResult",heading,new Vector2(620,390));
            ((RectTransform)panel).anchoredPosition = new Vector2(265,0);
            panel.parent.GetComponent<Image>().color = new Color(.01f,.025f,.06f,.12f);
            var badge = CreateImage(panel,"Badge",new Vector2(0,56),Vector2.one*80);
            badge.sprite = LoadSprite(icon);
            badge.preserveAspect = true;
            StyleParchmentLabel(CreateText(panel,"Result",20,TextAnchor.MiddleCenter,
                new Vector2(0,-36),new Vector2(540,90),detail));
            StyleParchmentButton(CreateButton(panel,"繼續",new Vector2(0,-125),new Vector2(200,50),() =>
            {
                if (panel.gameObject.activeInHierarchy) CompleteNode(n);
            }));
        }

        void MeetMerchant(MapNode n)
        {
            ClearTemp(_mapRoot);
            SetDefaultHudVisible(false);
            _phase = GamePhase.Map;
            var stage = StageSurface("MerchantRoad");
            StatusImage(stage.transform,"Shadow",new Vector2(265,-139),new Vector2(210,38),"ui_contact_shadow",new Color(0,0,0,.85f));
            var visitor = TripoProtagonistPreview.CreateBodyPreview(stage.transform, _progress, new Vector2(-265,-174), 340);
            visitor.SetStage(stage,StageKind.Market);
            visitor.RunIn(PlayerMove.Idle);
            var merchant = HumanoidPaperDollRig.Create(stage.transform,"Merchant",new Vector2(265,-153),1f);
            merchant.ApplyLoadout(new PaperDollLoadout {
                SkinTint = new Color(.79f,.59f,.44f), Hair = 2, Beard = 2,
                UnderclothesKey = "tunic", BootsKey = "boots"
            });
            merchant.SetFacing(Facing.Left,1f);
            var box = CreateImage(stage.transform,"Conversation",new Vector2(0,-247),new Vector2(1110,194));
            Frame(box,"slate");
            CreateText(box.transform,"Speaker",22,TextAnchor.MiddleLeft,new Vector2(-282,59),new Vector2(440,34),"流浪商人　·　老岑").color = GoldText;
            var line = CreateText(box.transform,"Speech",20,TextAnchor.MiddleLeft,new Vector2(0,15),new Vector2(1004,48),
                "「把刀收好，朋友。我這兒賣的是活著走到下一站的機會。」");
            void Choice(string label,int column,UnityEngine.Events.UnityAction action)
            {
                CreateButton(box.transform,label,new Vector2(-375+column*250,-45),new Vector2(224,48),action);
            }
            Choice("查看商品",0,Navigate(() => DoShop(n)));
            Choice("打聽消息",1,() => line.text = _progress.Turns < 8
                ? "「第八回合，獵首就會現身。趁早備好盾，別等腳步聲追上來。」"
                : "「遇上盜賊就替大夥清條路。名聲壞了，可不是幾枚金幣就能買回來的。」");
            Choice("襲擊商人",2,() =>
            {
                if (_mapRoot.Find("MerchantWarning")) return;
                var warning = Dialog("MerchantWarning","襲擊老岑？信用 −45",new Vector2(560,260));
                CreateButton(warning,"取消",new Vector2(-110,-46),new Vector2(190,56),() => Destroy(warning.parent.gameObject));
                CreateButton(warning,"確認襲擊",new Vector2(110,-46),new Vector2(190,56),() =>
                {
                    if (fightingMerchant) return;
                    fightingMerchant = true;
                    _progress.Credit = Mathf.Max(0,_progress.Credit-45);
                    StartCombat(false,false,"bg_ruins");
                });
            });
            Choice("離開",3,() => CompleteNode(n));
            RevealPopup(box);
        }

        void DoShop(MapNode n)
        {
            SetDefaultHudVisible(false);
            _phase = GamePhase.Map;
            ParchmentScene("流浪商人", new Vector2(980, 600), true);
            var goldLine = CreateText(_mapRoot, "ShopGold", 20, TextAnchor.MiddleCenter, new Vector2(0, 173), new Vector2(400, 32), "金幣：" + _progress.Gold);
            StyleParchmentLabel(goldLine);
            void ShopBtn(string label, Vector2 pos, Vector2 size, UnityEngine.Events.UnityAction act, string kind = "parchment")
            {
                StyleParchmentButton(CreateButton(_mapRoot, label, pos, size, act), kind);
            }
            ShopBtn("返回對話", new Vector2(0, -200), new Vector2(360, 50), Navigate(() => MeetMerchant(n)));
            if (_progress.MissingLimbs != 0)
                ShopBtn("再生藥（6金）", new Vector2(0, 85), new Vector2(260, 52), () =>
                {
                    if (_progress.Gold < 6) { Toast("金幣不足"); return; }
                    _progress.Gold -= 6;
                    _progress.MissingLimbs = 0;
                    System.Array.Clear(_progress.BodyWounds, 0, FighterActor.PartCount);
                    CompleteNode(n);
                });
            var a = EquipmentItem.WoodenBlade();
            var b = EquipmentItem.RoundShield();
            foreach (bool helm in new[] { true, false })
            {
                var armor = EquipmentItem.Armor(helm);
                ShopBtn(armor.NameZh + " (10金)", new Vector2(helm ? -160 : 160, 140), new Vector2(260, 52), () =>
                {
                    if (_progress.Gold < 10) { Toast("金幣不足"); return; }
                    _progress.Gold -= 10;
                    _progress.Equip(armor);
                    CompleteNode(n);
                });
            }
            ShopBtn(a.NameZh + " (8金)", new Vector2(-160, 20), new Vector2(260, 52), () =>
            {
                if (_progress.Gold >= 8) { _progress.Gold -= 8; _progress.Equip(a); Toast("買下 " + a.NameZh); CompleteNode(n); }
                else Toast("金幣不足");
            });
            ShopBtn(b.NameZh + " (8金)", new Vector2(160, 20), new Vector2(260, 52), () =>
            {
                if (_progress.Gold >= 8) { _progress.Gold -= 8; _progress.Equip(b); Toast("買下 " + b.NameZh); CompleteNode(n); }
                else Toast("金幣不足");
            });
            QueueRichPage();
            foreach (bool waist in new[] { true, false })
            {
                if (waist ? _progress.WaistBag : _progress.BackPack) continue;
                ShopBtn(waist ? "腰包 · 裝備 +4 格（8金）" : "背屯包 · 行囊 +4 格（8金）",
                    new Vector2(waist ? -160 : 160, -50), new Vector2(288, 48), () =>
                    {
                        if (_progress.Gold < 8) { Toast("金幣不足"); return; }
                        _progress.Gold -= 8;
                        if (waist) _progress.WaistBag = true;
                        else _progress.BackPack = true;
                        _progress.ArrangeInventory();
                        CompleteNode(n);
                    });
            }
            ShopBtn("離開", new Vector2(0, -122), new Vector2(220, 50), () => CompleteNode(n), "crimson");
        }
        #endregion

        #region Event
        void StartEvent(MapNode n)
        {
            SetDefaultHudVisible(true);
            _phase = GamePhase.Event;
            _currentEvent = ExploreEventCatalog.RandomEvent();
            _eventRolled = false;
            ClearTemp(_eventRoot);
            ClearTemp(_diceRoot);
            SetDefaultHudVisible(false);
            ParchmentScene("探索・" + _currentEvent.TitleZh, new Vector2(980, 560));
            var need = CreateText(_mapRoot, "Need", 18, TextAnchor.MiddleCenter, new Vector2(0, 148), new Vector2(700, 32),
                "需要行動：" + DiceRoller.FaceNameZh(_currentEvent.Required));
            StyleParchmentLabel(need, true);
            var body = CreateText(_mapRoot, "Body", 20, TextAnchor.MiddleCenter, new Vector2(0, 40), new Vector2(820, 160), _currentEvent.BodyZh);
            StyleParchmentLabel(body);
            var stakes = CreateText(_mapRoot, "EventStakes", 16, TextAnchor.MiddleCenter, new Vector2(0,-83),
                new Vector2(820,62), "擲一次，無法重擲\n" +
                $"成功：{(_currentEvent.SuccessGivesLoot ? "獲得裝備" : "金幣 +5")}、信用最多 +5　｜　" +
                $"失敗：生命 −{_currentEvent.FailDamage}{(_currentEvent.FailStartsCombat ? "，存活則進入戰鬥" : "")}");
            StyleParchmentLabel(stakes, true);
            QueueRichPage();
            StyleParchmentButton(CreateButton(_mapRoot, "擲行動骰", new Vector2(0, -160), new Vector2(240, 56), () => RollForEvent(n)), "crimson");
        }

        void RollForEvent(MapNode n)
        {
            if (_eventRolled) return;
            _eventRolled = true;
            var faces = _progress.BuildDieFaces();
            _eventRoll = faces[Random.Range(0, faces.Count)];
            bool ok = ExploreEventCatalog.Matches(_eventRoll, _currentEvent.Required);
            ClearTemp(_eventRoot);
            ClearTemp(_diceRoot);

            string result = (ok ? "成功" : "失敗") + "　｜　擲出：" + DiceRoller.FaceNameZh(_eventRoll) + "\n\n" +
                            (ok ? _currentEvent.SuccessZh : _currentEvent.FailZh);
            _logText.text = result;
            var story = _mapRoot.Find("Body").GetComponent<Text>();
            float center = story.rectTransform.anchoredPosition.x;
            foreach (string name in new[] { "Need", "Body", "EventStakes", "Btn_擲行動骰" })
            {
                var old = _mapRoot.Find(name);
                old.gameObject.SetActive(false);
                Destroy(old.gameObject);
            }
            var body = CreateText(_mapRoot, "EventResult", 20, TextAnchor.MiddleCenter, new Vector2(center, 40), new Vector2(820, 180), result);
            body.color = CreamText;

            string change;
            if (ok)
            {
                int creditBefore = _progress.Credit;
                _progress.Credit = Mathf.Min(100, _progress.Credit + 5);
                if (_currentEvent.SuccessGivesLoot)
                {
                    var loot = _currentEvent.TitleZh.Contains("旅人")
                        ? EquipmentItem.RoundShield()
                        : EquipmentCatalog.RandomLoot(false);
                    _progress.Equip(loot);
                    Toast("獲得 " + loot.NameZh);
                    change = "獲得 " + loot.NameZh;
                }
                else
                {
                    _progress.Gold += 5;
                    Toast("獲得 5 金幣");
                    change = "金幣 +5";
                }
                change += $"　｜　信用 +{_progress.Credit - creditBefore}";
                StyleParchmentButton(CreateButton(_mapRoot, "繼續", new Vector2(center, -160), new Vector2(220, 52), Continue), "crimson");
            }
            else
            {
                int hpBefore = _progress.Hp;
                _progress.TakeDamage(_currentEvent.FailDamage);
                change = $"生命 {hpBefore} → {_progress.Hp}";
                Toast("受傷 -" + _currentEvent.FailDamage);
                if (_progress.Hp <= 0)
                {
                    GameOver();
                    return;
                }
                if (_currentEvent.FailStartsCombat)
                {
                    StyleParchmentButton(CreateButton(_mapRoot, "迎戰", new Vector2(center, -160), new Vector2(220, 52), () =>
                    {
                        if (_phase != GamePhase.Event || n.Cleared) return;
                        n.Cleared = true;
                        StartCombat(false, false, "bg_ruins");
                    }), "crimson");
                }
                else
                {
                    StyleParchmentButton(CreateButton(_mapRoot, "繼續", new Vector2(center, -160), new Vector2(220, 52), Continue), "parchment");
                }
            }
            CreateText(_mapRoot, "EventChange", 18, TextAnchor.MiddleCenter,
                new Vector2(center,-85), new Vector2(820,42), change).color = GoldText;
            PageButtonIcon("繼續", "compass", 31f);
            PageButtonIcon("迎戰", "swords", 32f);

            void Continue()
            {
                if (_phase == GamePhase.Event && !n.Cleared) CompleteNode(n);
            }
        }

        #endregion

        #region Combat
        string RegionName => _progress.CurrentAct == 1 ? "壹 · 灰林渡口" : _progress.CurrentAct == 2 ? "貳 · 寒鐘城" : "叁 · 熔火王庭";

        // Unicorn Overlord foreground left-vs-right face-off (NO ground circles, NO 5-lane tiles)
        static readonly Vector2 PlayerSpot = new Vector2(-205f, -104f);
        static readonly Vector2 EnemySpot = new Vector2(248f, -104f);

        static readonly string[] StageNames =
        {
            "stage_01_ashwood_ferry", "stage_08_plains_road", "stage_06_ruined_chapel",
            "stage_10_swamp_marsh", "stage_15_war_camp",
            "stage_02_coldbell_keep", "stage_07_harbor_dock", "stage_04_city_street",
            "stage_05_sewer", "stage_11_castle_ramparts",
            "stage_03_molten_court", "stage_09_desert_canyon", "stage_14_cliff_bridge",
            "stage_13_colosseum", "stage_12_throne_hall"
        };

        static readonly StageKind[] BattleStages =
        {
            StageKind.Ferry, StageKind.Plains, StageKind.Chapel, StageKind.Marsh, StageKind.WarCamp,
            StageKind.Keep, StageKind.Dock, StageKind.Street, StageKind.Sewer, StageKind.Ramparts,
            StageKind.Court, StageKind.Canyon, StageKind.Bridge, StageKind.Arena, StageKind.Throne
        };

        StageKind BattleStage(bool elite, bool boss, string key)
        {
            int requested = System.Array.IndexOf(StageNames,key);
            if (requested >= 0) return BattleStages[requested];
            if (fightingMerchant) return StageKind.Market;
            int actBase = Mathf.Clamp(_progress.CurrentAct - 1, 0, 2) * 5;
            int node = _currentNodeId < 0 ? 0 : _currentNodeId;
            int offset = boss ? 4 : elite ? 2 : node % 4;
            return BattleStages[actBase+offset];
        }

        void StartCombat(bool elite, bool boss, string bg)
        {
            ResetRichMotion();
            SetDefaultHudVisible(false);
            _phase = GamePhase.Combat;
            ClearTemp(_mapRoot);
            ClearTemp(_eventRoot);
            ClearTemp(_combatRoot);
            ClearTemp(_diceRoot);
            _tripoPreview = null;
            _playerRig = null;

            var stage = CreateImage(_combatRoot, "Stage", Vector2.zero, new Vector2(1280, 720));
            stage.enabled = false;


            _titleText.text = boss ? "頭目戰" : elite ? "精銳戰" : "戰鬥";

            // 3. Long leftward ground cast shadows (match grid_cells_v4), not soft ovals / foot blobs
            var shadowSp = LoadUiSprite("ui_cast_shadow");
            if (shadowSp == null) shadowSp = LoadUiSprite("ui_contact_shadow");
            // Shadow art denser on its right (feet) and stretches left; shift center left so feet sit under the fighter.
            var shadowOff = new Vector2(-110f, -4f);
            var shadowSize = new Vector2(480f, 96f);
            _playerShadow = CreateImage(_combatRoot, "PlayerShadow", PlayerSpot + shadowOff, shadowSize);
            if (shadowSp != null)
            {
                _playerShadow.sprite = shadowSp;
                _playerShadow.color = Color.white;
                _playerShadow.preserveAspect = false;
            }
            else _playerShadow.color = new Color(0, 0, 0, .55f);
            _playerShadow.raycastTarget = false;
            _playerShadow.enabled = false; // figure shadow is projected from the paper doll
            // Keep shadows just above the stage plate so they sit on the ground art.
            var stageTf = _combatRoot.Find("Stage");
            if (stageTf != null) _playerShadow.transform.SetSiblingIndex(stageTf.GetSiblingIndex() + 1);

            _combat.OnCombatEnded = null;
            _combat.OnGearStripped = null;
            _combat.StartCombat(_progress, elite, boss, LoadSprite);

            if (fightingHero)
            {
                _combat.Enemy.NameZh = "誓劍勇者";
                _combat.Enemy.AttackPower = 6;
                _combat.SetupEnemyLoadout("hero");
            }
            else if (fightingMerchant)
            {
                _combat.Enemy.NameZh = "流浪商人";
                _combat.SetupEnemyLoadout("merchant");
            }
            else if (boss)
            {
                bool final = _progress.CurrentAct == 3;
                _combat.Enemy.NameZh = final ? "魔王・吞兵王" : _progress.CurrentAct == 2 ? "葬鐘守將" : "守門獄卒";
                _combat.SetupEnemyLoadout("boss");
            }
            else
            {
                _combat.Enemy.NameZh = elite
                    ? (_progress.CurrentAct == 1 ? "林地鐵衛" : _progress.CurrentAct == 2 ? "守鐘騎士" : "王庭禁衛")
                    : (_progress.CurrentAct == 1 ? "灰林野盜" : _progress.CurrentAct == 2 ? "霜港逃兵" : "燼土掠奪者");
                _combat.SetupEnemyLoadout(elite ? "sentinel" : "bandit");
            }

            _playerRigScale = 1.08f;
            _playerRig = HumanoidPaperDollRig.Create(_combatRoot, "PlayerRig", PlayerSpot, _playerRigScale);
            _playerRig.IsCombatStance = true;
            _tripoPreview = TripoProtagonistPreview.CreateBodyPreview(_combatRoot, _progress, PlayerSpot, 400 * _playerRigScale);
            _tripoPreview.SetStage(stage,BattleStage(elite,boss,bg));
            _tripoPreview.RunIn(PlayerMove.CombatIdle);
            _playerRig.Root.gameObject.SetActive(false);
            _playerImg = null;
            _enemyImg = null;
            _heldWeapon = null;
            _heldShield = null;

            _combat.OnGearStripped = (actor, part, item) =>
            {
                if (!actor.IsPlayer) _tripoPreview.ShowEnemy(actor,EnemySpot.x-PlayerSpot.x,_progress.CurrentAct);
                Toast("擊落裝備：【" + item.NameZh + "】已入戰利品池！");
            };

            // 5. Ultra-Slim Gothic Filigree Top HP Bars (NO heavy dark rectangular boxes!)
            // Painted bars on the new plate: left x 133-524 y 42-52, right x 758-1148 y 42-52.
            // Canvas center is (640,360) from top-left pixels.
            BuildTopHpBar(true, (133f+524f)*0.5f - 640f, 360f - 47f);
            BuildTopHpBar(false, (758f+1148f)*0.5f - 640f, 360f - 47f);

            RefreshCombatView();
            BuildDiceButtons();
            // Paper-doll battle: entrance is the assembled rest pose, not a full-frame clip.
            if (_playerRig != null) _playerRig.PlayAnim(RigAnimState.Idle);
        }

        System.Collections.IEnumerator PlayUoClip(HumanoidPaperDollRig rig, string prefix, int count, bool loop)
        {
            if (rig == null) yield break;
            int i = 0;
            while (rig != null)
            {
                rig.SetPaintedCombat(prefix + "_" + i.ToString("00"));
                yield return new WaitForSeconds(0.09f);
                i++;
                if (i >= count)
                {
                    if (!loop) break;
                    i = 0;
                }
            }
        }

        void BuildTopHpBar(bool isPlayer, float x, float y)
        {
            // Dark recessed track behind the ornate gothic frame
            var root = CreateImage(_combatRoot, isPlayer ? "PlayerHpRoot" : "EnemyHpRoot", new Vector2(x, y), new Vector2(512, 42));
            root.color = Color.clear;
            root.raycastTarget = false;

            float side = isPlayer ? 1f : -1f;
            var panel = StatusImage(root.transform, "DuelPlate", new Vector2(0, 10), new Vector2(422, 66), "ui_card_panel", Color.white);
            panel.type = Image.Type.Sliced;
            var title = CreateText(root.transform, "FighterName", 20, isPlayer ? TextAnchor.MiddleLeft : TextAnchor.MiddleRight,
                new Vector2(-side * 86, 23), new Vector2(204, 30), isPlayer ? _progress.HeroNameZh : _combat.Enemy.NameZh);
            title.supportRichText = false;
            title.color = GoldText;
            title.raycastTarget = false;
            var track = CreateImage(root.transform, "Track", Vector2.zero, new Vector2(384, 12));
            track.color = new Color(.09f, .055f, .04f);
            track.raycastTarget = false;

            var fill = CreateImage(track.transform, "Fill", new Vector2(isPlayer ? -192f : 192f, 0), new Vector2(384f, 12f));
            fill.rectTransform.pivot = new Vector2(isPlayer ? 0f : 1f, 0.5f);
            var fillSp = isPlayer ? LoadUiSprite("ui_hp_fill_player") : null;
            if (fillSp != null) { fill.sprite = fillSp; fill.color = Color.white; }
            else fill.color = isPlayer ? new Color(.34f, .74f, .42f, 1f) : new Color(.78f, .18f, .16f, 1f);
            fill.raycastTarget = false;

            // Slim gothic wrought-iron & antique-gold filigree bar frame overlaid cleanly on top
            var frame = CreateImage(root.transform, "OrnateFrame", Vector2.zero, new Vector2(540, 152));
            frame.enabled = false;
            var frameSp = LoadUiSprite("ui_hp_frame_ornate");
            if (frameSp != null)
            {
                frame.sprite = frameSp;
                frame.type = Image.Type.Simple;
                frame.preserveAspect = true;
                frame.color = Color.white;
                if (!isPlayer) frame.rectTransform.localScale = new Vector3(-1f, 1f, 1f);
            }
            else frame.color = new Color(.74f, .58f, .28f, .9f);
            frame.raycastTarget = false;

            // Clean crisp nameplate & HP text directly underneath the slim bar
            var txt = CreateText(root.transform, isPlayer ? "PHP" : "EHP", 22,
                TextAnchor.MiddleCenter,
                new Vector2(side * 92, 23), new Vector2(128, 32), "");
            txt.color = Color.white;
            txt.fontStyle = FontStyle.Bold;
            var outline = txt.gameObject.AddComponent<Outline>();
            outline.effectColor = new Color(0.05f, 0.05f, 0.06f, 0.95f);
            outline.effectDistance = new Vector2(1.6f, -1.6f);
            txt.raycastTarget = false;

            // 3D Metallic Heater Shield Block Badge (replacing plain "擋0" text!)
            var shBadge = CreateImage(root.transform, "ShieldBadge", new Vector2(side * 174, 23), new Vector2(30, 30));
            var shSp = LoadUiSprite("ui_icon_shield");
            if (shSp != null) { shBadge.sprite = shSp; shBadge.preserveAspect = true; shBadge.color = Color.white; }
            else shBadge.color = new Color(.45f, .50f, .58f, 1f);
            shBadge.raycastTarget = false;
            var shTxt = CreateText(shBadge.transform, "BlockVal", 15, TextAnchor.MiddleCenter, new Vector2(0, -1), new Vector2(30, 24), "0");
            shTxt.color = Color.white;
            shTxt.fontStyle = FontStyle.Bold;
            shTxt.raycastTarget = false;

            if (isPlayer)
            {
                _playerHpText = txt;
                _playerHpFill = fill;
                _playerBlockText = shTxt;
            }
            else
            {
                _enemyHpText = txt;
                _enemyHpFill = fill;
                _enemyBlockText = shTxt;
            }
        }

        void RefreshCombatView()
        {
            if (_combat.Player == null || _combat.Enemy == null) return;
            _combat.SyncPlayerEquipment();

            if (_tripoPreview != null)
                _tripoPreview.SetAnchoredPosition(PlayerSpot);

            if (_playerRig != null)
            {
                bool useTripo = _tripoPreview != null;
                if (useTripo) _tripoPreview.ShowBody(_progress);
                _playerRig.Root.gameObject.SetActive(!useTripo);
                _playerRig.IsCombatStance = true;
                _playerRig.ApplyPlayer(_progress);
                _playerRig.Root.anchoredPosition = PlayerSpot;
                _playerRig.SetFacing(Facing.Right, _playerRigScale);
                bool sevArm = (_progress.MissingLimbs & (1 << (int)BodyPart.RightArm)) != 0;
                bool sevLeg = (_progress.MissingLimbs & (1 << (int)BodyPart.LeftLeg)) != 0;
                bool pMissing = sevArm || sevLeg;
                bool hasTunic = _progress.Underclothes != null;
                bool hasArmor = _progress.Armor != null;
                bool hasBoots = _progress.Boots != null; // severed pose keeps the boot on the remaining leg
                bool hasHelm = _progress.Helmet != null;
                bool hasShield = _progress.HasShield;
                bool hasWeapon = _progress.HasWeapon && !sevArm;
                int gearBits = (hasTunic ? 1 : 0) + (hasArmor ? 1 : 0) + (hasBoots ? 1 : 0) + (hasHelm ? 1 : 0) + (hasShield ? 1 : 0) + (hasWeapon ? 1 : 0);
                // Skeletal paper doll cut from the approved painted protagonist. Do not swap full frames.
                _playerRig.EnableUoPaperDoll(false, sevLeg);
                _playerRig.SetUoGear(hasArmor, hasBoots, hasShield, hasWeapon);
                var layers = new System.Collections.Generic.List<string>();
                if (_progress.ShadowMask) layers.Add("overlay_shadow_mask");
                if (false)
                {
                    if (hasTunic) layers.Add("outfit_tunic");
                    if (hasArmor) layers.Add("outfit_armor");
                    if (hasBoots) layers.Add("outfit_boots");
                    if (hasHelm) layers.Add("outfit_helm");
                    if (hasShield) layers.Add("outfit_shield");
                    if (hasWeapon) layers.Add("outfit_weapon");
                }
                else if (hasArmor || hasBoots || hasHelm)
                {
                    if (hasArmor) layers.Add("outfit_armor");
                    if (hasBoots) layers.Add("outfit_boots");
                    if (hasHelm) layers.Add("outfit_helm");
                }
                _playerRig.SetPaintedOverlays(System.Array.Empty<string>());
            }
            _tripoPreview.ShowEnemy(_combat.Enemy,EnemySpot.x-PlayerSpot.x,_progress.CurrentAct);

            ShowCombatHp(_combat.Player.Hp, _combat.Enemy.Hp);

            string pStyle = _progress.IsUnarmed ? "拳" : _progress.Weapon.NameZh;
            string eStyle = _combat.Enemy.HasActiveWeapon ? _combat.Enemy.EquipWeapon.NameZh : "空手拳";
            string pFocus = _combat.Player.FocusBonus > 0 ? $" · 蓄+{_combat.Player.FocusBonus}" : "";
            DrawCondition(_combatRoot, "PlayerBody", new Vector2(-576,284), _combat.Player.Wounds, _combat.Player.MissingLimbs);
            DrawCondition(_combatRoot, "EnemyBody", new Vector2(576,284), _combat.Enemy.Wounds, _combat.Enemy.MissingLimbs);
            if (_playerBlockText != null) _playerBlockText.text = _combat.Player.Block.ToString();
            if (_enemyBlockText != null) _enemyBlockText.text = _combat.Enemy.Block.ToString();
            _logText.text = _combat.LogZh;
        }

        Vector2 FighterPoint(FighterActor f) => f.IsPlayer ? PlayerSpot : EnemySpot;

        static readonly string[] DieIcons = { "attack", "defense", "heal", "move", "turn", "blank", "heavy" };

        void DrawCondition(Transform parent, string key, Vector2 at, int[] wounds, int missing, bool map = false)
        {
            var plate = parent.Find(key);
            if (plate == null || !plate.gameObject.activeSelf)
            {
                plate = new GameObject(key, typeof(RectTransform)).transform;
                plate.SetParent(parent,false);
                ((RectTransform)plate).anchoredPosition = at;
            }
            else ClearTemp(plate);
            if (!map)
            {
                var badge = CreateImage(plate, "ConditionBadge", Vector2.zero, new Vector2(82,116));
                Plate(badge, Surface.Glass);
                badge.raycastTarget = false;
            }
            DrawBody(plate, wounds, missing, map ? 142 : 96);
        }

        void DrawBody(Transform parent, int[] injuries, int missing, float figH, FighterActor actor = null)
        {
            bool targeting = actor != null;
            float figW = figH * 1.08f;
            void RenderPart(BodyPart part)
            {
                int wounds = injuries[(int)part];
                bool severed = (missing & (1 << (int)part)) != 0;
                bool leg = part == BodyPart.LeftLeg || part == BodyPart.RightLeg;
                float side = part == BodyPart.LeftLeg || part == BodyPart.LeftArm || part == BodyPart.Torso ? 1 : -1;
                var image = CreateImage(parent, part.ToString(), Vector2.zero, new Vector2(figW,figH));
                image.sprite = LoadSprite("condition_" + part);
                image.raycastTarget = false;
                image.color = severed ? new Color(.36f,.03f,.08f) :
                    wounds >= 2 ? new Color(1,.12f,.08f) :
                    wounds == 1 ? new Color(1,.65f,.1f) :
                    StatusCream;

                if (targeting)
                {
                    Vector2 point = part == BodyPart.Head ? new Vector2(0, 0.43f * figH) :
                        part == BodyPart.Torso ? new Vector2(0, 0.10f * figH) :
                        leg ? new Vector2(side*16, -0.26f * figH) :
                        new Vector2(side*0.25f * figW, 0.20f * figH);
                    var card = new Vector2(side*119, leg ? -102 : part == BodyPart.Head || part == BodyPart.Torso ? 136 : -5);
                    var delta = card - point;
                    var line = StatusImage(parent,"Leader",(point+card)/2,new Vector2(delta.magnitude,1.5f),"ui_status_white",GoldText);
                    line.rectTransform.localRotation = Quaternion.Euler(0,0,Mathf.Atan2(delta.y,delta.x)*Mathf.Rad2Deg);
                    StatusImage(parent,"Pin",point,Vector2.one*10,"ui_status_diamond",Color.white);
                    var gear = actor.GearOnPart(part);
                    string partName = part == BodyPart.Head ? "頭" : part == BodyPart.Torso ? "身" :
                        part == BodyPart.LeftArm ? "左手" : part == BodyPart.RightArm ? "右手" :
                        part == BodyPart.LeftLeg ? "左腳" : "右腳";
                    var btn = CreateButton(parent, "", card, new Vector2(116,62), () => ResolveRound(part));
                    btn.name = "Target_" + part;
                    btn.image.sprite = LoadUiSprite("ui_card_panel");
                    btn.image.type = Image.Type.Sliced;
                    btn.image.color = Color.white;
                    btn.interactable = !severed;
                    var highlight = CreateImage(btn.transform,"Amber",Vector2.zero,new Vector2(105,52));
                    highlight.color = new Color(.55f,.22f,.06f,.9f);
                    highlight.raycastTarget = false;
                    highlight.enabled = false;
                    var label = CreateText(btn.transform,"Part",17,TextAnchor.MiddleCenter,new Vector2(0,12),
                        new Vector2(110,26),partName + (severed ? "　斷肢" : $"　{FighterActor.Accuracy(part)}%"));
                    label.color = GoldText;
                    var detail = CreateText(btn.transform,"Gear",15,TextAnchor.MiddleCenter,new Vector2(0,-12),
                        new Vector2(104,23),severed ? "不可瞄準" : gear?.NameZh ?? "無裝備");
                    detail.resizeTextForBestFit = true;
                    detail.resizeTextMinSize = 10;
                    detail.resizeTextMaxSize = 15;
                    if (severed) return;
                    var original = image.color;
                    var trigger = btn.gameObject.AddComponent<EventTrigger>();
                    void Highlight(EventTriggerType type, bool on)
                    {
                        var entry = new EventTrigger.Entry { eventID = type };
                        entry.callback.AddListener(_ =>
                        {
                            image.color = on ? new Color(1,.56f,.1f) : original;
                            line.color = on ? image.color : GoldText;
                            highlight.enabled = on;
                        });
                        trigger.triggers.Add(entry);
                    }
                    Highlight(EventTriggerType.PointerEnter,true);
                    Highlight(EventTriggerType.PointerExit,false);
                }
            }

            RenderPart(BodyPart.LeftLeg);
            RenderPart(BodyPart.RightLeg);
            RenderPart(BodyPart.Torso);
            RenderPart(BodyPart.Head);
            RenderPart(BodyPart.RightArm);
            RenderPart(BodyPart.LeftArm);
        }

        void ResolveRound(BodyPart target)
        {
            if (!animating) StartCoroutine(PlayRound(target));
        }

        void ShowCombatHp(int player, int enemy)
        {
            void SetHp(Image fill, Text label, int hp, int max)
            {
                label.text = $"{hp}/{max}";
                if (fill) fill.rectTransform.localScale = new Vector3(Mathf.Clamp01((float)hp / Mathf.Max(1, max)), 1, 1);
            }
            SetHp(_playerHpFill, _playerHpText, player, _combat.Player.MaxHp);
            SetHp(_enemyHpFill, _enemyHpText, enemy, _combat.Enemy.MaxHp);
        }

        System.Collections.IEnumerator PlayRound(BodyPart target)
        {
            animating = true;
            ClearTemp(_diceRoot);
            var a = PlayerSpot;
            var b = EnemySpot;
            int playerHp = _combat.Player.Hp, enemyHp = _combat.Enemy.Hp;
            _combat.ResolvePlayerActionsInOrder(target);
            DrawBattleDockInventory();
            var exchanges = _combat.Exchanges;
            for (int index = 0; index <= exchanges.Count; index++)
            {
                if (_combat.EnemyInitialRoll != null && index == _combat.EnemyTurnStart)
                {
                    var enemyDice = _combat.EnemyDice;
                    string Faces(System.Collections.Generic.IList<DieFace> faces)
                    {
                        var labels = new string[faces.Count];
                        for (int i = 0; i < faces.Count; i++)
                            labels[i] = DieFaceName(i);
                        return string.Join("　",labels);
                        string DieFaceName(int i) => DiceRoller.FaceNameZh(faces[i]) +
                            (enemyDice.Locked.Contains(i) ? "（鎖定）" : "");
                    }
                    var panel = CreateImage(_combatRoot,"EnemyDiceBanner",new Vector2(0,-95),new Vector2(640,36));
                    panel.color = new Color(.035f,.07f,.11f,.94f);
                    panel.raycastTarget = false;
                    var turn = CreateText(panel.transform,"EnemyDiceTurn",20,TextAnchor.MiddleCenter,
                        Vector2.zero,new Vector2(620,36),"敵方回合 · 擲骰");
                    turn.color = GoldText;
                    turn.raycastTarget = false;
                    yield return new WaitForSecondsRealtime(.35f);
                    turn.text = "敵方擲骰 · " + Faces(_combat.EnemyInitialRoll);
                    yield return new WaitForSecondsRealtime(.5f);
                    if (enemyDice.RerollUsed)
                    {
                        turn.text = "敵方重擲 · " + Faces(enemyDice.CurrentRoll);
                        yield return new WaitForSecondsRealtime(.5f);
                    }
                    Destroy(panel.gameObject);
                }
                if (index == exchanges.Count) break;
                var action = exchanges[index];
                bool brace = action.label == "舉盾";
                bool SameGuard(int i) => brace && i >= 0 && i < exchanges.Count &&
                    exchanges[i].player == action.player && exchanges[i].label == action.label;
                bool stacking = SameGuard(index - 1);
                bool dodge = action.label == "側步";
                if (!stacking) _tripoPreview.Exchange(action.player, action.label);
                bool onEnemy = action.player != brace;
                var at = onEnemy ? b : a;
                var caption = CreateText(_combatRoot,"Damage",30,TextAnchor.MiddleCenter,at+Vector2.up*210,
                    new Vector2(260,60),action.label+(action.damage>0 ? $"  −{action.damage}" : ""));
                caption.color = GoldText;
                caption.enabled = false;
                CombatFlare flare = null;
                bool heavy = action.label == "重擊" || action.label == "居合斬" || action.label == "盾反";
                float hold = action.damage > 0 ? (heavy ? .065f : .035f) : 0;
                float duration = stacking ? .26f : .5f;
                for (float elapsed=0;elapsed<duration;elapsed+=Mathf.Min(Time.unscaledDeltaTime,.08f))
                {
                    // Hold contact locally, then recover within the same half-second exchange.
                    float contactTime = duration * .4f;
                    float recovery = Mathf.InverseLerp(contactTime + hold, duration, elapsed);
                    float t = elapsed < contactTime ? elapsed / duration : .4f + .6f * recovery;
                    if (hold > 0) _tripoPreview.SetExchangeTime(t * .5f);
                    float k = hold > 0 ? (elapsed < contactTime ? Mathf.SmoothStep(0,1,elapsed/contactTime) :
                        1 - Mathf.SmoothStep(0,1,recovery)) : Mathf.Sin(t*Mathf.PI);
                    float recoil = action.damage > 0 ? Mathf.Sin(Mathf.Sqrt(recovery)*Mathf.PI) * (heavy ? 1.45f : 1) : 0;
                    _tripoPreview.SetAnchoredPosition(a+Vector2.right*(brace ? 0 : action.player ? 265*k : dodge ? -90*k : -16*recoil));
                    _tripoPreview.EnemyPose(brace ? 0 : action.player ? (dodge ? 90*k : 18*recoil) : -265*k,
                        brace ? (action.player ? 0 : 8*k) : action.player && action.damage>0 ? -12*recoil : 0);
                    if (elapsed >= contactTime && !caption.enabled)
                    {
                        caption.enabled = true;
                        if (_playerBlockText) _playerBlockText.text = action.playerBlock.ToString();
                        if (_enemyBlockText) _enemyBlockText.text = action.enemyBlock.ToString();
                        if (action.damage > 0)
                        {
                            if (action.player) enemyHp = Mathf.Max(0, enemyHp - action.damage);
                            else playerHp = Mathf.Max(0, playerHp - action.damage);
                            ShowCombatHp(playerHp, enemyHp);
                            effects.PlayOneShot(impactSound);
                        }
                        else if (action.label == "格擋") effects.PlayOneShot(guardSound,.72f);
                        else if (dodge || action.label == "未命中") effects.PlayOneShot(whooshSound,.48f);
                        var contactOffset = (action.player, action.label) switch
                        {
                            (true, "盾反") => new Vector2(-54,216),
                            (false, "格擋") when !_combat.IsBoss && !_combat.Player.HasActiveShield => new Vector2(17,250),
                            (true, "居合斬") => new Vector2(-28,252),
                            (true, "攻擊") when _combat.Player.EquipWeapon?.TypeId == "wooden_blade" => new Vector2(-72,246),
                            (false, "重擊") when _combat.IsBoss && _progress.CurrentAct >= 2 => new Vector2(62,300),
                            _ => new Vector2(onEnemy ? -28 : 28,178)
                        };
                        int bossAct = !action.player && _combat.IsBoss ? _progress.CurrentAct : 0;
                        flare = CombatFlare.Spawn(_combatRoot, at + contactOffset, onEnemy, action.label, bossAct);
                        caption.transform.SetAsLastSibling();
                        var outline = caption.GetComponent<Outline>();
                        outline.effectColor = new Color(.08f,.035f,.12f,.96f);
                        outline.effectDistance = new Vector2(2,-2);
                    }
                    if (flare) flare.Advance(Mathf.InverseLerp(contactTime,duration,elapsed));
                    caption.rectTransform.anchoredPosition = at+Vector2.up*(218+60*t) +
                        Vector2.right*(onEnemy ? 95 : -95);
                    yield return null;
                }
                if (flare) Destroy(flare.gameObject);
                Destroy(caption.gameObject);
                if (SameGuard(index + 1)) continue;
                _tripoPreview.SetAnchoredPosition(a);
                _tripoPreview.PlayMove(PlayerMove.CombatIdle);
                _tripoPreview.EnemyPose(0,0);
                _tripoPreview.EnemyMove(PlayerMove.CombatIdle);
            }
            if (!_combat.Enemy.IsAlive)
                for (float t=0;t<1;t+=Time.unscaledDeltaTime/.45f)
                {
                    _tripoPreview.EnemyPose(0,Mathf.SmoothStep(0,-86,t));
                    yield return null;
                }
            animating = false;
            if (_combat.Phase == CombatPhase.CheckEnd)
            {
                OnCombatEnded();
                yield break;
            }
            RefreshCombatView();
            BuildDiceButtons();
        }

        void ChooseTarget()
        {
            if (!_combat.NeedsTarget)
            {
                ResolveRound(BodyPart.Torso);
                return;
            }
            BuildDiceButtons(true);
            var aim = CreateImage(_diceRoot, "Aim", Vector2.zero, new Vector2(410, 500));
            aim.sprite = LoadUiSprite("ui_card_panel");
            aim.type = Image.Type.Sliced;
            var brass = new Color(.81f, .66f, .39f, .68f);
            foreach (int side in new[] {-1,1})
            {
                foreach (int end in new[] {-1,1})
                {
                    StatusImage(aim.transform,"Border",new Vector2(side*157,end*236),new Vector2(42,1),"ui_status_white",brass);
                    StatusImage(aim.transform,"Rail",new Vector2(side*191,end*202),new Vector2(1,42),"ui_status_white",brass);
                    var corner = StatusImage(aim.transform,"Corner",new Vector2(side*184.5f,end*229.5f),
                        new Vector2(19,1),"ui_status_white",brass);
                    corner.rectTransform.localRotation = Quaternion.Euler(0,0,-45*side*end);
                    StatusImage(aim.transform,"Stud",new Vector2(side*184.5f,end*229.5f),Vector2.one*9,"ui_status_diamond",brass);
                }
            }
            var title = CreateText(aim.transform, "AimTitle", 23, TextAnchor.MiddleCenter, new Vector2(0, 208),
                new Vector2(300, 38), "◆　部位瞄準　◆");
            title.color = GoldText;
            DrawBody(aim.transform, _combat.Enemy.Wounds, _combat.Enemy.MissingLimbs, 286, _combat.Enemy);
            CreateText(aim.transform,"AimHint",15,TextAnchor.MiddleCenter,new Vector2(0,-160),new Vector2(350,26),"點選部位攻擊，命中有機會擊落裝備");
            var backDice = CreateButton(aim.transform, "返回骰盤", new Vector2(0, -198), new Vector2(180, 46), ShowRoll);
            Frame(backDice.image, "slate");
            RevealPopup(aim);
        }

        void OpenBattleBagOverlay(bool reveal = true)
        {
            BuildDiceButtons(true);
            var backdrop = CreateImage(_diceRoot, "BagOverlay", new Vector2(0, -148), new Vector2(1214, 396));
            OrnatePanel(backdrop, "leather");
            var header = CreateText(backdrop.transform, "H", 18, TextAnchor.MiddleLeft, new Vector2(-280, 162), new Vector2(580, 32),
                "戰前換裝與行囊（擲骰前可自由調整裝備與使用消耗品）");
            header.color = GoldText;
            DrawInventory(backdrop.transform, true);
            var closeBtn = CreateButton(backdrop.transform, "收起行囊", new Vector2(492, 162), new Vector2(158, 42), () => BuildDiceButtons());
            OrnateButton(closeBtn.image, "parchment");
            StyleExpedition(backdrop.transform);
            if (reveal) RevealPopup(backdrop);
        }

        void BuildDiceButtons(bool popup = false)
        {
            ClearTemp(_diceRoot);

            // 1. Warm Aged-Parchment Baroque Gold-Scrollwork Injury Plaques (Left = Player, Right = Enemy)
            foreach (int x in new[] { -564, 564 })
            {
                var card = CreateImage(_diceRoot, "Condition", new Vector2(x, 82), new Vector2(150, 232));
                card.gameObject.SetActive(false);
                var pFrame = LoadUiSprite("ui_injury_plaque") ?? HumanoidPaperDollRig.LoadPartSprite("ui_parchment_frame");
                if (pFrame != null) { card.sprite = pFrame; card.preserveAspect = true; card.color = Color.white; }
                else OrnatePanel(card, "parchment");
                card.raycastTarget = false;
                var lbl = CreateText(card.transform, "Lbl", 14, TextAnchor.MiddleCenter, new Vector2(0, 96), new Vector2(126, 24),
                    x < 0 ? "我方傷勢" : "敵方傷勢");
                lbl.color = GoldText;
                lbl.fontStyle = FontStyle.Bold;
                lbl.raycastTarget = false;
            }

            // 2. Top Center Compact Embossed Antique-Gold Circular Turn Medallion
            var emblem = CreateImage(_diceRoot, "RoundEmblem", new Vector2(0, 318), new Vector2(84, 84));
            emblem.sprite = null; emblem.color = Color.clear;
            var embSp = LoadUiSprite("ui_turn_emblem") ?? HumanoidPaperDollRig.LoadPartSprite("ui_turn_emblem");
            if (embSp != null) { emblem.sprite = embSp; emblem.preserveAspect = true; emblem.color = Color.white; }
            else { emblem.sprite = null; emblem.color = Color.clear; }
            emblem.raycastTarget = false;
            var rNum = CreateText(emblem.transform, "Round", 17, TextAnchor.MiddleCenter, new Vector2(0, 1), new Vector2(72, 48),
                "第 " + _combat.Round + "\n回合");
            rNum.color = new Color(.99f, .92f, .66f);
            rNum.fontStyle = FontStyle.Bold;
            rNum.raycastTarget = false;

            // 3. Slim Wrought-Iron & Antique-Gold Stage Nameplate Ribbon below Medallion
            var ribbon = CreateImage(_diceRoot, "Forecast", new Vector2(0, 260), new Vector2(_combat.SpecialReady ? 342 : 254, 38));
            ribbon.gameObject.SetActive(_combat.SpecialReady && !popup);
            var ribSp = LoadUiSprite("ui_stage_ribbon");
            if (false && ribSp != null && !_combat.SpecialReady)
            {
                ribbon.sprite = ribSp;
                ribbon.color = Color.white;
            }
            else OrnateButton(ribbon, _combat.SpecialReady ? "crimson" : "iron");
            Plate(ribbon,Surface.Warning);
            ribbon.raycastTarget = false;
            var intent = CreateText(ribbon.transform, "Intent", 16, TextAnchor.MiddleCenter, Vector2.zero, new Vector2(330, 28),
                _combat.SpecialReady ? _combat.Intent : RegionName);
            intent.color = _combat.SpecialReady ? new Color(1f, .76f, .44f) : GoldText;
            intent.raycastTarget = false;

            if (popup) return;

            DrawBattleDockInventory();
            var entry = CreateButton(_diceRoot, _combat.Phase == CombatPhase.PlayerAssign ? "查看骰盤" : "骰子",
                new Vector2(0,-235),new Vector2(194,60),ShowRoll);
            entry.name = "RollHit";
            Plate(entry.image, Surface.Focus);
            entry.GetComponentInChildren<Text>().color = Color.white;
        }

        void DrawDiceCluster(Transform parent,float scale)
        {
            LoadDiceArt();
            var shadow = CreateImage(parent,"DiceShadow",new Vector2(0,-32)*scale,new Vector2(202,36)*scale);
            shadow.sprite = LoadUiSprite("ui_contact_shadow");
            shadow.color = new Color(0,0,0,.87f);
            shadow.raycastTarget = false;
            for (int i=-1;i<=1;i++)
            {
                var die = CreateImage(parent,"IdleDie_"+(i+1),new Vector2(i*60,i==0 ? 15 : -12)*scale,Vector2.one*(62*scale));
                die.color = Color.clear;
                die.raycastTarget = false;
                die.transform.localScale = Vector3.one*(.57f*scale);
                var view = die.gameObject.AddComponent<BattleDieView>();
                view.Build(_combat.Dice,i+1,i==0 ? DieFace.Defense : DieFace.Attack,diceArt);
                view.Pose(Quaternion.Euler(-22,26,-i*13));
            }
        }

        Image DiceCurtain()
        {
            BuildDiceButtons(true);
            var panel = CreateImage(_diceRoot,"DicePanel",Vector2.zero,Vector2.zero);
            panel.rectTransform.anchorMin = Vector2.zero;
            panel.rectTransform.anchorMax = Vector2.one;
            panel.color = new Color(0,0,0,.74f);
            panel.raycastTarget = true;
            return panel;
        }

        void ShowRoll()
        {
            if (_combat.Phase == CombatPhase.PlayerAssign) { DrawRoll(false); return; }
            if (_combat.Phase != CombatPhase.PlayerRoll) return;
            var panel = DiceCurtain();
            DrawDiceCluster(panel.transform,1.65f);
            CreateText(panel.transform,"RollTitle",30,TextAnchor.MiddleCenter,new Vector2(0,204),
                new Vector2(500,52),$"第 {_combat.Round} 回合　·　行動骰 × {_progress.DiceCount}").color = GoldText;
            var roll = CreateButton(panel.transform,"擲骰子",new Vector2(0,-174),new Vector2(256,68),() =>
            {
                if (!panel || !panel.isActiveAndEnabled || _combat.Phase != CombatPhase.PlayerRoll) return;
                _combat.BeginPlayerRoll();
                DrawRoll(true);
            });
            Plate(roll.image,Surface.Focus);
            roll.GetComponentInChildren<Text>().color = Color.white;
            var back = CreateButton(panel.transform,"返回換裝",new Vector2(0,-259),new Vector2(176,46),() =>
            {
                if (panel && panel.isActiveAndEnabled && _combat.Phase == CombatPhase.PlayerRoll) BuildDiceButtons();
            });
            Plate(back.image,Surface.Row);
            back.GetComponentInChildren<Text>().color = CreamText;
        }

        Sprite[] diceArt;
        AudioClip diceClack;
        Vector2[] dieStops;
        Quaternion[] dieAngles;
        readonly System.Random tossRandom = new System.Random();

        void LoadDiceArt()
        {
            if (diceArt == null)
            {
                diceArt = System.Array.ConvertAll(DieIcons, key => LoadSprite("rune_" + key));
                diceClack = Resources.Load<AudioClip>("dice_clack");
            }
        }

        void DrawRoll(bool animate)
        {
            LoadDiceArt();
            var panel = DiceCurtain();
            var tray = panel.gameObject.AddComponent<CanvasGroup>();
            var header = CreateImage(panel.transform,"RollHeader",new Vector2(0,310),new Vector2(1280,100));
            header.color = new Color(.035f,.065f,.10f,1);
            header.raycastTarget = false;
            var title = CreateText(panel.transform,"RollTitle",23,TextAnchor.MiddleCenter,new Vector2(0,331),
                new Vector2(1120,42),"擲骰中…");
            title.color = GoldText;
            int count = _combat.PendingActions.Count;
            if (dieStops == null || dieStops.Length != count || (animate && !_combat.Dice.RerollUsed))
            {
                dieStops = new Vector2[count];
                dieAngles = new Quaternion[count];
                for (int i=0;i<count;i++) dieAngles[i] = Quaternion.identity;
            }
            var models = new BattleDieView[count];
            var badges = new Image[count];
            var locked = _combat.Dice.Locked;
            for (int i = 0; i < count; i++)
            {
                var face = _combat.PendingActions[i];
                int index = i;
                var button = CreateButton(panel.transform, "", dieStops[i], Vector2.one*110, () =>
                {
                    if (!tray || !tray.isActiveAndEnabled || !tray.interactable) return;
                    if (!locked.Add(index)) locked.Remove(index);
                    DrawRoll(false);
                });
                button.name = "Die_" + i;
                button.transition = Selectable.Transition.None;
                button.image.sprite = diceArt[(int)face];
                button.image.color = Color.clear;
                var shadow = CreateImage(button.transform,"Shadow",new Vector2(0,-47),new Vector2(154,42));
                shadow.sprite = LoadUiSprite("ui_contact_shadow");
                shadow.raycastTarget = false;
                models[i] = button.gameObject.AddComponent<BattleDieView>();
                var gear = _combat.Dice.Source(i);
                models[i].Build(_combat.Dice,i,face,diceArt,gear);
                models[i].Pose(dieAngles[i]);
                string source = gear == null ? "base" : gear.IsWeapon ? "weapon" : "job";
                badges[i] = Badge(source, new Vector2(0, -54));
                if (gear != null && !gear.IsWeapon && !gear.IsJob)
                    badges[i].sprite = LoadSprite("gear_"+BaseIconKey(gear.Id));
                badges[i].enabled = !animate || locked.Contains(i);
                if (locked.Contains(i)) Badge("lock", new Vector2(45, 45));

                Image Badge(string key, Vector2 position)
                {
                    var badge = CreateImage(button.transform, key, position, Vector2.one * 32);
                    badge.sprite = LoadSprite("rune_" + key);
                    badge.raycastTarget = false;
                    return badge;
                }
            }

            var controls = new GameObject("DiceControls",typeof(RectTransform));
            controls.transform.SetParent(panel.transform,false);
            Button Control(string label, float x, UnityEngine.Events.UnityAction click)
            {
                var b = CreateButton(controls.transform,label,new Vector2(x,-277),new Vector2(184,56),() =>
                {
                    if (tray && tray.isActiveAndEnabled && tray.interactable) click();
                });
                Plate(b.image,label=="依序執行" ? Surface.Focus : Surface.Row);
                b.GetComponentInChildren<Text>().color = CreamText;
                return b;
            }
            Control("重擲", -206, () =>
            {
                if (_combat.TryReroll()) DrawRoll(true);
            }).interactable = _combat.Dice.CanReroll;
            Control("依序執行", 0, ChooseTarget);
            Control("收起", 206, () => BuildDiceButtons());
            void Ready()
            {
                foreach (var badge in badges) badge.enabled = true;
                tray.interactable = true;
                controls.SetActive(true);
                title.text = $"第 {_combat.Round} 回合　·　點選骰子鎖定或解鎖" +
                    (_combat.SpecialReady ? $"　｜　敵方：{_combat.Intent}" : "");
                title.resizeTextForBestFit = true;
                title.resizeTextMinSize = 16;
                title.resizeTextMaxSize = 23;
                var summary = CreateText(panel.transform,"Preview",19,TextAnchor.MiddleCenter,new Vector2(0,287),
                    new Vector2(1170,40),_combat.Preview);
                summary.color = CreamText;
                summary.resizeTextForBestFit = true;
                summary.resizeTextMinSize = 13;
                summary.resizeTextMaxSize = 19;
            }
            if (!animate) Ready();
            else
            {
                controls.SetActive(false);
                tray.interactable = false;
                StartCoroutine(TossDice(tray,models,Ready));
            }
        }

        System.Collections.IEnumerator TossDice(CanvasGroup tray, BattleDieView[] dice, System.Action ready)
        {
            var locked = _combat.Dice.Locked;
            var starts = (Vector2[])dieStops.Clone();
            var travel = new Vector2[dice.Length];
            var angles = (Quaternion[])dieAngles.Clone();
            int held = 0;
            float bottom = locked.Count>0 ? -6 : -165;
            const float top = 170;
            Vector2 Track(Vector2 p) => new Vector2(Mathf.PingPong(p.x+518,1036)-518,
                bottom+Mathf.PingPong(p.y-bottom,top-bottom));
            for (int i=0;i<dice.Length;i++)
            {
                if (locked.Contains(i))
                {
                    dieStops[i] = new Vector2((held++-(locked.Count-1)*.5f)*138,-155);
                    continue;
                }
                // Choose a reflected path whose natural endpoint leaves every die clickable.
                float best = -1;
                for (int trial=0;trial<96;trial++)
                {
                    var path = new Vector2(tossRandom.Next(1150,2450)*(i%2==0 ? -1 : 1),tossRandom.Next(-980,981));
                    var end = Track(starts[i]+path);
                    float gap = float.MaxValue;
                    for (int j=0;j<i;j++)
                        if (!locked.Contains(j)) gap = Mathf.Min(gap,Vector2.Distance(end,dieStops[j]));
                    if (gap<=best) continue;
                    best = gap;
                    travel[i] = path;
                    dieStops[i] = end;
                    if (gap>164) break;
                }
                dieAngles[i] = Quaternion.Euler(24,10,tossRandom.Next(-7,8));
            }
            const float duration = 1.42f;
            int impact = 0;
            for (float elapsed = 0; tray && tray.isActiveAndEnabled; elapsed += Time.unscaledDeltaTime)
            {
                for (int i = 0; i < dice.Length; i++)
                {
                    var rect = (RectTransform)dice[i].transform;
                    if (locked.Contains(i))
                    {
                        rect.anchoredPosition = Vector2.Lerp(starts[i],dieStops[i],Mathf.SmoothStep(0,1,elapsed/.34f));
                        continue;
                    }
                    float t = Mathf.Clamp01(elapsed/(duration+i*.047f));
                    float progress = 1-(1-t)*(1-t);
                    float direction = i%2==0 ? -1 : 1;
                    float hop = Mathf.Abs(Mathf.Sin(t*Mathf.PI*4))*Mathf.Pow(1-t,1.35f);
                    var ground = Track(starts[i]+travel[i]*progress);
                    rect.anchoredPosition = Vector2.Lerp(starts[i],ground,Mathf.Clamp01(t*10));
                    var model = (RectTransform)rect.Find("Model");
                    model.anchoredPosition = Vector2.up*(hop*62);
                    model.localScale = Vector3.one*(1+.15f*hop);
                    var spin = Quaternion.Euler(720*direction*progress,1080*progress,720*progress);
                    dice[i].Pose(spin*Quaternion.Slerp(angles[i],dieAngles[i],progress));
                }
                if (elapsed >= (impact+1)*duration/4 && impact<4)
                {
                    if (diceClack) effects.PlayOneShot(diceClack,.74f-impact*.12f);
                    impact++;
                }
                if (elapsed >= duration+(dice.Length-1)*.047f) break;
                yield return null;
            }
            if (!tray || !tray.isActiveAndEnabled) yield break;
            ready();
        }

        void OnCombatEnded()
        {
            ClearTemp(_diceRoot);
            var n = GetNode(_currentNodeId);
            if (_progress.Hp <= 0 || (_combat.Player != null && !_combat.Player.IsAlive))
            {
                GameOver();
                return;
            }

            var names = new List<string>();
            if (_combat.LootPool.Count > 0)
            {
                foreach (var item in _combat.LootPool)
                {
                    _progress.AddToPack(item, !item.IsConsumable);
                    names.Add(item.NameZh);
                }
                Toast("拾取擊落裝備：" + string.Join("、", names));
            }

            if (fightingHero)
            {
                _map.Revive = Random.Range(4, 9);
                fightingHero = false;
                if (n != null && n.Cleared) ShowMap();
                else if (n != null) EnterNode(n);
                else ShowMap();
                return;
            }
            if (!fightingMerchant && !_combat.IsBoss)
                _progress.Credit = Mathf.Min(100, _progress.Credit + (_combat.IsElite ? 12 : 6));

            // Standard post-combat loot chance
            if (_combat.LootPool.Count == 0 && (_combat.IsElite || _combat.IsBoss || Random.value < 0.55f))
            {
                var loot = EquipmentCatalog.RandomLoot(_combat.IsBoss || _progress.NodesCleared > 2);
                _progress.AddToPack(loot, !loot.IsConsumable);
                names.Add(loot.NameZh);
            }

            var panel = CreateImage(_eventRoot,"BattleRewards",Vector2.zero,new Vector2(630,320));
            Frame(panel,"slate");
            CreateText(panel.transform,"Victory",28,TextAnchor.MiddleCenter,new Vector2(0,102),
                new Vector2(560,46),"戰勝 · " + _combat.Enemy.NameZh).color = GoldText;
            CreateText(panel.transform,"Spoils",20,TextAnchor.MiddleCenter,new Vector2(0,12),
                new Vector2(570,110),$"金幣 +{_combat.VictoryGold}　　剩餘生命 {_progress.Hp}/{_progress.MaxHp}\n" +
                (names.Count == 0 ? "沒有額外掉落" : "取得：" + string.Join("、",names)));
            CreateButton(panel.transform,"繼續",new Vector2(0,-98),new Vector2(218,52),() =>
            {
                if (!panel.gameObject.activeSelf) return;
                panel.gameObject.SetActive(false);
                ClearTemp(_eventRoot);
                if (n != null) CompleteNode(n);
                else ShowMap();
            });
            RevealPopup(panel);
        }

        void JourneySummary(float y)
        {
            var summary = CreateText(_mapRoot, "JourneySummary", 18, TextAnchor.MiddleCenter,
                new Vector2(0, y), new Vector2(780, 38),
                $"{_progress.HeroNameZh}　·　第 {_progress.CurrentAct} 區　·　{_progress.Turns} 回合　·　信用 {_progress.Credit}");
            StyleParchmentLabel(summary, true);
        }

        void GameOver()
        {
            SetDefaultHudVisible(false);
            _phase = GamePhase.GameOver;
            ClearTemp(_combatRoot);
            ClearTemp(_eventRoot);
            ClearTemp(_diceRoot);
            ParchmentScene("旅途中斷", new Vector2(900, 520));
            var hint = CreateText(_mapRoot, "OverHint", 20, TextAnchor.MiddleCenter, new Vector2(0, 95), new Vector2(760, 48), "銘兵未歸……再試一次？");
            StyleParchmentLabel(hint);
            JourneySummary(36);
            StyleParchmentButton(CreateButton(_mapRoot, "讀取戰前存檔", new Vector2(0, -40), new Vector2(280, 58), () => LoadRun(slot)), "crimson");
            StyleParchmentButton(CreateButton(_mapRoot, "回標題", new Vector2(0, -120), new Vector2(240, 54), ShowTitle), "parchment");
            QueueRichPage();
        }

        // Verification / SmokeTest helpers (Editor SmokeTest screenshot capture)
        public void TestCreationLook(int hair, int beard, int skin, int scar)
        {
            ClearTemp(_combatRoot);
            ClearTemp(_diceRoot);
            ClearTemp(_eventRoot);
            _progress = new PlayerProgress();
            _progress.HeroNameZh = "無銘之徒";
            _progress.Weapon = EquipmentItem.Fist();
            _progress.ShadowMask = false;
            _progress.Hair = hair;
            _progress.Beard = beard;
            _progress.Skin = skin;
            _progress.Scar = scar;
            crest = 1;
            Identity();
        }

        public void TestOutfitPartial(string mode)
        {
            _progress = new PlayerProgress();
            _progress.HeroNameZh = "無銘之徒";
            _progress.Weapon = EquipmentItem.Fist();
            _progress.ShadowMask = false;
            _progress.MissingLimbs = 0;
            StartCombat(false, false, "bg_forest");
            if (mode == "tunic") _progress.Equip(EquipmentItem.PeasantTunic());
            else if (mode == "weapon") _progress.Equip(EquipmentItem.WoodenBlade());
            else if (mode == "shield") _progress.Equip(EquipmentItem.RoundShield());
            else if (mode == "armor")
            {
                _progress.Equip(EquipmentItem.PeasantTunic());
                _progress.Equip(EquipmentItem.Armor(false));
            }
            _combat.SyncPlayerEquipment();
            RefreshCombatView();
            BuildDiceButtons();
        }

        public void TestOpenCreation(int step)
        {
            _progress = new PlayerProgress { Birth = -1, Youth = -1, Motive = -1 };
            _progress.Weapon = EquipmentItem.Fist();
            _progress.ShadowMask = false;
            crest = 1;
            if (step == 1) Identity();
            else if (step == 2) BackstoryStep();
            else BannerStep();
        }

        public void TestStartBattleBare()
        {
            _progress = new PlayerProgress();
            _progress.HeroNameZh = "無銘之徒";
            _progress.Weapon = EquipmentItem.Fist();
            _progress.ShadowMask = false;
            StartCombat(false, false, "bg_forest");
        }

        public void TestOpenBattleBagEquipped()
        {
            _progress.Equip(EquipmentItem.PeasantTunic());
            _progress.Equip(EquipmentItem.Armor(true));
            _progress.Equip(EquipmentItem.Armor(false));
            _progress.Equip(EquipmentItem.WoodenBlade());
            _progress.Equip(EquipmentItem.RoundShield());
            _progress.Equip(EquipmentItem.TravelerBoots());
            _progress.AddToPack(EquipmentItem.Bandage());
            _progress.AddToPack(EquipmentItem.HealingPotion());
            _progress.AddToPack(EquipmentItem.RegenPotion());
            _combat.SyncPlayerEquipment();
            RefreshCombatView();
            OpenBattleBagOverlay();
        }

        public void TestShowStage(string stageKey, bool elite, bool boss, string preset)
        {
            // Stage showcase must show the normal fighter, not the severed/stripped demo state.
            _progress = new PlayerProgress();
            _progress.HeroNameZh = "無銘之徒";
            _progress.Weapon = EquipmentItem.Fist();
            _progress.ShadowMask = false;
            _progress.MissingLimbs = 0;
            StartCombat(elite, boss, stageKey);
            if (!string.IsNullOrEmpty(preset)) _combat.SetupEnemyLoadout(preset);
            RefreshCombatView();
        }

        public void TestDemoSeverAndStrip()
        {
            // Bare convict severed demo: clear gear so limb loss is obvious on the UO base body.
            _progress.Helmet = null;
            _progress.Armor = null;
            _progress.Underclothes = null;
            _progress.Boots = null;
            _progress.Shield = null;
            _progress.Weapon = EquipmentItem.Fist();
            _progress.SecondWeapon = null;
            _combat.SyncPlayerEquipment();

            // Player loses RightArm (falls back to left-hand fist!) and Legs
            _progress.MissingLimbs = (1 << (int)BodyPart.RightArm) | (1 << (int)BodyPart.LeftLeg);
            _combat.Player.MissingLimbs = _progress.MissingLimbs;
            _combat.Player.Wounds[(int)BodyPart.RightArm] = 3;
            _combat.Player.Wounds[(int)BodyPart.LeftLeg] = 3;
            _combat.Player.Wounds[(int)BodyPart.Torso] = 1;

            // Enemy gets RightArm weapon & Head helmet stripped!
            _combat.TryStripEnemyGear(_combat.Enemy, BodyPart.RightArm, true);
            _combat.TryStripEnemyGear(_combat.Enemy, BodyPart.Head, true);
            _combat.Enemy.Wounds[(int)BodyPart.RightArm] = 2;
            _combat.Enemy.Wounds[(int)BodyPart.Head] = 1;

            RefreshCombatView();
            BuildDiceButtons();
        }
        #endregion
    }
}
