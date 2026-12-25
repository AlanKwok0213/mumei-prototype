using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;
using UnityEngine.SceneManagement;

namespace Mumei
{
    /// <summary>
    /// Runtime-built prototype for 《無銘之途》.
    /// Drop this on an empty GameObject in Bootstrap scene (or use Editor menu).
    /// </summary>
    public class GameBootstrap : MonoBehaviour
    {
        public static GameBootstrap Instance;

        PlayerProgress _progress;
        MapGenerator _map;
        CombatController _combat = new CombatController();
        ExploreEventDef _currentEvent;
        GamePhase _phase = GamePhase.Title;
        int _currentNodeId = -1;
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

        // Combat view
        readonly Dictionary<int, RectTransform> _laneSlots = new Dictionary<int, RectTransform>();
        Image _playerImg;
        Image _enemyImg;
        Text _playerHpText;
        Text _enemyHpText;

        void Awake()
        {
            Instance = this;
            Application.targetFrameRate = 60;
            _progress = new PlayerProgress();
            BuildUi();
            ShowTitle();
        }

        void Update()
        {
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

            _mapRoot = new GameObject("MapRoot").transform;
            _mapRoot.SetParent(canvasGo.transform, false);

            _combatRoot = new GameObject("CombatRoot").transform;
            _combatRoot.SetParent(canvasGo.transform, false);

            _eventRoot = new GameObject("EventRoot").transform;
            _eventRoot.SetParent(canvasGo.transform, false);

            _diceRoot = new GameObject("DiceRoot").transform;
            _diceRoot.SetParent(canvasGo.transform, false);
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

        Button CreateButton(Transform parent, string label, Vector2 pos, Vector2 size, UnityEngine.Events.UnityAction onClick)
        {
            var img = CreateImage(parent, "Btn_" + label, pos, size);
            img.color = new Color(0.45f, 0.18f, 0.18f, 0.92f);
            var btn = img.gameObject.AddComponent<Button>();
            btn.targetGraphic = img;
            btn.onClick.AddListener(onClick);
            var txt = CreateText(img.transform, "Label", 20, TextAnchor.MiddleCenter, Vector2.zero, size, label);
            txt.raycastTarget = false;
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
                Destroy(root.GetChild(i).gameObject);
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
            SetDefaultHudVisible(true);
            _phase = GamePhase.Title;
            ClearTemp(_mapRoot);
            ClearTemp(_combatRoot);
            ClearTemp(_eventRoot);
            ClearTemp(_diceRoot);
            SetDefaultHudVisible(false);
            var cover = CreateImage(_mapRoot, "Title", Vector2.zero, new Vector2(1280,720));
            cover.sprite = LoadSprite("title_refined");
            void Menu(int y, UnityEngine.Events.UnityAction action)
            {
                var button = CreateButton(_mapRoot, "", new Vector2(347,y), new Vector2(340,54), action);
                button.image.color = Color.clear;
            }
            Menu(56, () => Slots(true));
            Menu(-21, () => LoadRun(PlayerPrefs.GetInt("lastSlot", 1)));
            Menu(-98, () => Slots(false));
            Menu(-173, Settings);
        }

        [System.Serializable]
        class Checkpoint
        {
            public PlayerProgress player;
            public MapGenerator map;
            public int node;
        }

        int slot;
        static string Key(int index) => "mumei.run.v1." + index;

        void Panel(string heading)
        {
            ClearTemp(_mapRoot);
            SetBg("bg_forest");
            CreateImage(_mapRoot, "Panel", Vector2.zero, new Vector2(940,610)).color = new Color(.06f,.05f,.04f,.94f);
            CreateText(_mapRoot, "Heading", 30, TextAnchor.MiddleCenter, new Vector2(0,245), new Vector2(900,60), heading);
            Option("回標題", -246, ShowTitle);
        }

        void Option(string label, float y, UnityEngine.Events.UnityAction action)
        {
            CreateButton(_mapRoot, label, new Vector2(0,y), new Vector2(410,56), action);
        }

        void Settings()
        {
            Panel("設定");
            Option("全螢幕切換", 90, () => Screen.fullScreen = !Screen.fullScreen);
            Option("音效：" + (AudioListener.volume > 0 ? "開" : "關"), 0, () =>
            {
                AudioListener.volume = AudioListener.volume > 0 ? 0 : 1;
                Settings();
            });
        }

        void Slots(bool create)
        {
            Panel(create ? "選擇新旅途存檔" : "載入遊戲");
            for (int i = 1; i <= 4; i++)
            {
                int index = i;
                bool used = PlayerPrefs.HasKey(Key(index));
                Option($"卷宗 {index}　" + (used ? "已有旅途" : "空白"), 225 - i * 80, () =>
                {
                    if (!create) { LoadRun(index); return; }
                    slot = index;
                    if (!used) { StartRun(); return; }
                    Panel("出發時會覆蓋原有旅途");
                    Option("確認新旅途", 0, StartRun);
                });
            }
        }

        void LoadRun(int index)
        {
            if (!PlayerPrefs.HasKey(Key(index)))
            {
                Panel("未有存檔");
                Option("選擇其他卷宗", 0, () => Slots(false));
                return;
            }
            var save = JsonUtility.FromJson<Checkpoint>(PlayerPrefs.GetString(Key(index)));
            slot = index;
            _progress = save.player;
            _map = save.map;
            _currentNodeId = save.node;
            ShowMap();
        }

        void ShowHelp()
        {
            _logText.text =
                "【戰鬥】每回合擲行動骰（攻擊／防禦／回復／移動／轉身／空白），可重擲一次。\n" +
                "面向重要：正擊×1、側擊×1.35、背擊×1.75。\n" +
                "【探索】事件要求特定行動面，成功有獎，失敗受傷或戰鬥。\n" +
                "【裝備】戰鬥與寶箱取得，改變骰面與數值。";
        }

        void StartRun()
        {
            _progress = new PlayerProgress();
            Panel("一　人物身份");
            Option("日本　木刀", 110, () => Appearance("japanese", "木刀"));
            Option("歐洲　木棍", 20, () => Appearance("european", "木棍"));
            Option("中國　木杖", -70, () => Appearance("chinese", "木杖"));
        }

        void Appearance(string origin, string weapon)
        {
            _progress.Portrait = "char_v16_" + origin;
            var item = EquipmentItem.WoodenBlade();
            item.Id = "starter_" + origin;
            item.NameZh = weapon;
            item.DescriptionZh = "故鄉帶來的" + weapon;
            _progress.Equip(item);
            Panel("二　樣貌・黑面具白眼");
            var portrait = CreateImage(_mapRoot, "Portrait", new Vector2(-320,0), new Vector2(250,380));
            portrait.sprite = LoadSprite(_progress.Portrait);
            portrait.preserveAspect = true;
            Option("原色補丁布衣", 70, () => Banner(false));
            Option("灰燼補丁布衣", -20, () => Banner(true));
            Option("返回身份", -120, StartRun);
        }

        void Banner(bool ash)
        {
            _progress.AshHood = ash;
            Panel("三　選擇旗號並出發");
            Option("黑面白瞳", 60, () => Depart("黑面白瞳"));
            Option("灰燼之翼", -30, () => Depart("灰燼之翼"));
            Option("重新建立", -130, StartRun);
        }

        void Depart(string banner)
        {
            _progress.Banner = banner;
            _progress.HeroNameZh = banner + "・無銘者";
            NextRegion();
        }

        void NextRegion()
        {
            _map = new MapGenerator();
            _map.Generate(6);
            _map.Nodes[_map.BossId].TitleZh = _progress.CurrentAct == 3 ? "吞兵王" : "吞兵餘影";
            _currentNodeId = _map.StartId;
            ShowMap();
        }

        void ShowMap()
        {
            _phase = GamePhase.Map;
            ClearTemp(_mapRoot);
            ClearTemp(_combatRoot);
            ClearTemp(_eventRoot);
            ClearTemp(_diceRoot);
            SetBg("bg_map");
            SetDefaultHudVisible(false);

            // mark availability
            foreach (var n in _map.Nodes)
            {
                n.Available = false;
                n.Reachable = n.Cleared || n.Id == _currentNodeId;
            }
            var cur = GetNode(_currentNodeId);
            if (cur != null)
            {
                foreach (var nid in cur.NextIds)
                {
                    var next = GetNode(nid);
                    if (cur.Cleared && next != null && !next.Cleared) next.Available = true;
                }
                // if current not cleared, it is the one to enter
                if (!cur.Cleared) cur.Available = true;
            }

            // painted map scene (v2): medallions, dotted routes, samurai, parchment scroll
            PaintedMapView.Build(_mapRoot, _map.Nodes, _currentNodeId, _progress, LoadSprite, OnClickNode);
            PlayerPrefs.SetString(Key(slot), JsonUtility.ToJson(new Checkpoint
                { player = _progress, map = _map, node = _currentNodeId }));
            PlayerPrefs.SetInt("lastSlot", slot);
            PlayerPrefs.Save();
            CreateButton(_mapRoot, $"第 {_progress.CurrentAct} 區・存檔離開", new Vector2(485,-305), new Vector2(240,48), ShowTitle);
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
            if (id != _currentNodeId) _progress.Turns++;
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
                    DoShop(n);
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
            if (n.Type == NodeType.Boss)
            {
                if (_progress.CurrentAct < 3)
                {
                    _progress.CurrentAct++;
                    _progress.Heal(_progress.MaxHp);
                    NextRegion();
                    return;
                }
                _phase = GamePhase.Victory;
                SetDefaultHudVisible(true);
                ClearTemp(_mapRoot);
                ClearTemp(_combatRoot);
                _titleText.text = "銘兵歸還";
                _hintText.text = $"吞兵王倒下，萬千銘兵重歸故主。世人只記得那面「{_progress.Banner}」旗。";
                CreateButton(_mapRoot, "回標題", new Vector2(0, -120), new Vector2(240, 56), ShowTitle);
                return;
            }
            ShowMap();
        }

        void DoChest(MapNode n)
        {
            var loot = EquipmentCatalog.RandomLoot(_progress.NodesCleared > 3);
            _progress.Equip(loot);
            Toast("寶箱：" + loot.NameZh + " — " + loot.DescriptionZh);
            _logText.text = "打開寶箱，得到【" + loot.NameZh + "】\n" + loot.DescriptionZh;
            CompleteNode(n);
        }

        void DoRest(MapNode n)
        {
            int heal = Mathf.Max(8, _progress.MaxHp / 3);
            _progress.Heal(heal);
            Toast("篝火回復 " + heal + " HP");
            _logText.text = "你在篝火旁歇息，傷勢好轉。";
            CompleteNode(n);
        }

        void DoShop(MapNode n)
        {
            SetDefaultHudVisible(true);
            ClearTemp(_mapRoot);
            _phase = GamePhase.Map;
            _titleText.text = "流浪商人";
            _hintText.text = "金幣：" + _progress.Gold;
            if (_progress.MissingLimbs != 0)
                CreateButton(_mapRoot, "再生藥（6金）", new Vector2(0, 85), new Vector2(240, 56), () =>
                {
                    if (_progress.Gold < 6) { Toast("金幣不足"); return; }
                    _progress.Gold -= 6;
                    _progress.MissingLimbs = 0;
                    CompleteNode(n);
                });
            var a = EquipmentItem.WoodenBlade();
            var b = EquipmentItem.RoundShield();
            CreateButton(_mapRoot, a.NameZh + " (8金)", new Vector2(-140, 0), new Vector2(240, 56), () =>
            {
                if (_progress.Gold >= 8) { _progress.Gold -= 8; _progress.Equip(a); Toast("買下 " + a.NameZh); CompleteNode(n); }
                else Toast("金幣不足");
            });
            CreateButton(_mapRoot, b.NameZh + " (8金)", new Vector2(140, 0), new Vector2(240, 56), () =>
            {
                if (_progress.Gold >= 8) { _progress.Gold -= 8; _progress.Equip(b); Toast("買下 " + b.NameZh); CompleteNode(n); }
                else Toast("金幣不足");
            });
            CreateButton(_mapRoot, "離開", new Vector2(0, -90), new Vector2(200, 48), () => CompleteNode(n));
        }
        #endregion

        #region Event
        void StartEvent(MapNode n)
        {
            SetDefaultHudVisible(true);
            _phase = GamePhase.Event;
            _currentEvent = ExploreEventCatalog.RandomEvent();
            _eventRolled = false;
            ClearTemp(_mapRoot);
            ClearTemp(_eventRoot);
            ClearTemp(_diceRoot);
            SetBg("bg_forest");
            _titleText.text = "探索・" + _currentEvent.TitleZh;
            _hintText.text = "需要行動：" + DiceRoller.FaceNameZh(_currentEvent.Required);
            _logText.text = _currentEvent.BodyZh;
            CreateButton(_eventRoot, "擲行動骰", new Vector2(0, -40), new Vector2(220, 56), () => RollForEvent(n));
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
            _logText.text = "擲出：" + DiceRoller.FaceNameZh(_eventRoll) + "\n\n" +
                            (ok ? _currentEvent.SuccessZh : _currentEvent.FailZh);

            if (ok)
            {
                if (_currentEvent.SuccessGivesLoot)
                {
                    var loot = _currentEvent.TitleZh.Contains("旅人")
                        ? EquipmentItem.RoundShield()
                        : EquipmentCatalog.RandomLoot(false);
                    _progress.Equip(loot);
                    Toast("獲得 " + loot.NameZh);
                }
                else
                {
                    _progress.Gold += 5;
                    Toast("獲得 5 金幣");
                }
                CreateButton(_eventRoot, "繼續", new Vector2(0, -80), new Vector2(200, 48), () => CompleteNode(n));
            }
            else
            {
                _progress.TakeDamage(_currentEvent.FailDamage);
                Toast("受傷 -" + _currentEvent.FailDamage);
                if (_progress.Hp <= 0)
                {
                    GameOver();
                    return;
                }
                if (_currentEvent.FailStartsCombat)
                {
                    CreateButton(_eventRoot, "迎戰", new Vector2(0, -80), new Vector2(200, 48), () =>
                    {
                        n.Cleared = true; // event consumed
                        StartCombat(false, false, "bg_ruins");
                    });
                }
                else
                {
                    CreateButton(_eventRoot, "繼續", new Vector2(0, -80), new Vector2(200, 48), () => CompleteNode(n));
                }
            }
        }
        #endregion

        #region Combat
        void StartCombat(bool elite, bool boss, string bg)
        {
            SetDefaultHudVisible(false);
            _phase = GamePhase.Combat;
            ClearTemp(_mapRoot);
            ClearTemp(_eventRoot);
            ClearTemp(_combatRoot);
            ClearTemp(_diceRoot);
            SetBg(bg);
            _titleText.text = boss ? "頭目戰" : elite ? "精銳戰" : "戰鬥";

            // Lane slots visual
            for (int i = 0; i < ActionResolver.LaneSize; i++)
            {
                var slot = CreateImage(_combatRoot, "Slot" + i, new Vector2(-320 + i * 160, -40), new Vector2(140, 12));
                slot.color = new Color(1f, 1f, 1f, 0.15f);
                _laneSlots[i] = slot.rectTransform;
            }

            _playerImg = CreateImage(_combatRoot, "Player", new Vector2(-160, 40), new Vector2(180, 220));
            _enemyImg = CreateImage(_combatRoot, "Enemy", new Vector2(160, 40), new Vector2(160, 200));
            _playerHpText = CreateText(_combatRoot, "PHP", 20, TextAnchor.MiddleCenter, new Vector2(-400, 290), new Vector2(440, 50), "");
            _enemyHpText = CreateText(_combatRoot, "EHP", 20, TextAnchor.MiddleCenter, new Vector2(400, 290), new Vector2(440, 50), "");

            _combat.OnCombatEnded = OnCombatEnded;
            _combat.StartCombat(_progress, elite, boss, LoadSprite);
            _playerImg.preserveAspect = true;
            if (_progress.AshHood) _playerImg.color = new Color(.72f,.77f,.84f);
            if (_combat.Player.IdleSprite != null) _playerImg.sprite = _combat.Player.IdleSprite;
            if (_combat.Enemy.IdleSprite != null) _enemyImg.sprite = _combat.Enemy.IdleSprite;
            _playerImg.preserveAspect = true;
            _enemyImg.preserveAspect = true;
            RefreshCombatView();
            BuildDiceButtons();
        }

        void RefreshCombatView()
        {
            if (_combat.Player == null) return;
            PlaceFighter(_playerImg, _combat.Player);
            PlaceFighter(_enemyImg, _combat.Enemy);
            _playerHpText.text = _combat.Player.NameZh + " HP " + _combat.Player.Hp + "/" + _combat.Player.MaxHp +
                                 "  擋" + _combat.Player.Block + "  向" + (_combat.Player.Facing == Facing.Right ? "→" : "←");
            _enemyHpText.text = _combat.Enemy.NameZh + " HP " + _combat.Enemy.Hp + "/" + _combat.Enemy.MaxHp +
                                "  擋" + _combat.Enemy.Block + "  向" + (_combat.Enemy.Facing == Facing.Right ? "→" : "←");
            _logText.text = _combat.LogZh;
            // flip sprite by facing
            _playerImg.rectTransform.localScale = new Vector3(_combat.Player.Facing == Facing.Right ? 1 : -1, 1, 1);
            _enemyImg.rectTransform.localScale = new Vector3(_combat.Enemy.Facing == Facing.Right ? 1 : -1, 1, 1);
        }

        void PlaceFighter(Image img, FighterActor f)
        {
            float x = -320 + f.Position * 160;
            img.rectTransform.anchoredPosition = new Vector2(x, 40);
        }

        static readonly string[] DieIcons = { "attack", "defense", "heal", "move", "turn", "blank", "heavy" };

        void DrawBody(FighterActor actor, float x, bool targeting = false, bool combo = false)
        {
            void Part(BodyPart part, float dx, float y, float width, float height)
            {
                int wounds = actor.Wounds[(int)part];
                var pos = new Vector2(x + dx, y);
                var size = new Vector2(width, height);
                Image image;
                if (targeting)
                    image = CreateButton(_diceRoot, FighterActor.Accuracy(part) + "%", pos, size,
                        () => ResolveRound(part, combo)).image;
                else
                    image = CreateImage(_diceRoot, part.ToString(), pos, size);
                if (actor.Missing(part))
                {
                    image.color = Color.black;
                    if (targeting) image.GetComponent<Button>().interactable = false;
                    return;
                }
                image.color = wounds == 0 ? new Color(.18f,.55f,.42f) :
                    wounds == 1 ? new Color(.85f,.56f,.14f) : new Color(.73f,.18f,.14f);
            }
            float scale = targeting ? 1f : .56f;
            float center = targeting ? 0 : 145;
            Part(BodyPart.Head, 0, center + 111*scale, 62*scale, 54*scale);
            Part(BodyPart.Torso, 0, center + 24*scale, 84*scale, 108*scale);
            Part(BodyPart.RightArm, -78*scale, center + 17*scale, 62*scale, 106*scale);
            Part(BodyPart.LeftArm, 78*scale, center + 17*scale, 62*scale, 106*scale);
            Part(BodyPart.Legs, 0, center - 91*scale, 78*scale, 110*scale);
        }

        void ResolveRound(BodyPart target, bool combo)
        {
            _combat.ResolvePlayerActionsInOrder(target, combo);
            if (_phase != GamePhase.Combat) return;
            RefreshCombatView();
            BuildDiceButtons();
        }

        void ChooseTarget(bool combo)
        {
            if (!_combat.NeedsTarget)
            {
                ResolveRound(BodyPart.Torso, false);
                return;
            }
            BuildDiceButtons(true);
            CreateImage(_diceRoot, "Aim", Vector2.zero, new Vector2(310, 480)).color = new Color(.09f,.08f,.1f,.98f);
            CreateText(_diceRoot, "AimTitle", 22, TextAnchor.MiddleCenter, new Vector2(0,183),
                new Vector2(300,40), combo ? "連擊 · 命中率" : "瞄準 · 命中率");
            DrawBody(_combat.Enemy, 0, true, combo);
            CreateButton(_diceRoot, "返回骰盤", new Vector2(0,-193), new Vector2(155,44), ShowRoll);
        }

        void BuildDiceButtons(bool popup = false)
        {
            ClearTemp(_diceRoot);
            DrawBody(_combat.Player, -546);
            DrawBody(_combat.Enemy, 546);
            CreateText(_diceRoot, "Round", 26, TextAnchor.MiddleCenter, new Vector2(0,290),
                new Vector2(250,55), "第 " + _combat.Round + " 回合");
            if (popup) return;
            var lines = _combat.LogZh.Split('\n');
            CreateText(_diceRoot, "LastAction", 18, TextAnchor.MiddleCenter, new Vector2(0,-132),
                new Vector2(930,60), string.Join("\n", lines, 0, Mathf.Min(2, lines.Length)));
            CreateButton(_diceRoot, "裝備", new Vector2(-210,-250), new Vector2(140,52), () =>
            {
                BuildDiceButtons(true);
                CreateImage(_diceRoot, "Gear", Vector2.zero, new Vector2(580,320)).color = new Color(.1f,.1f,.13f,.98f);
                CreateText(_diceRoot, "Items", 22, TextAnchor.MiddleCenter, Vector2.zero, new Vector2(530,240),
                    "武器：" + _progress.Weapon.NameZh + "　盾：" + (_progress.Shield?.NameZh ?? "無") +
                    "\n\n背包：" + string.Join("、", _progress.Inventory.ConvertAll(item => item.NameZh)));
                CreateButton(_diceRoot, "收起", new Vector2(0,-210), new Vector2(140,52), () => BuildDiceButtons());
            });
            CreateButton(_diceRoot, _combat.Phase == CombatPhase.PlayerRoll ? "擲骰 × " + _progress.DiceCount : "骰盤",
                new Vector2(0,-250), new Vector2(210,58), ShowRoll);
            CreateButton(_diceRoot, "戰報", new Vector2(210,-250), new Vector2(140,52), () =>
            {
                BuildDiceButtons(true);
                CreateImage(_diceRoot, "History", Vector2.zero, new Vector2(810,420)).color = new Color(.09f,.08f,.1f,.98f);
                CreateText(_diceRoot, "Log", 18, TextAnchor.UpperLeft, Vector2.zero, new Vector2(740,360),
                    string.Join("\n", lines, 0, Mathf.Min(12, lines.Length)));
                CreateButton(_diceRoot, "收起", new Vector2(0,-255), new Vector2(140,52), () => BuildDiceButtons());
            });
        }

        void ShowRoll()
        {
            if (_combat.Phase == CombatPhase.PlayerRoll) _combat.BeginPlayerRoll();
            BuildDiceButtons(true);
            CreateImage(_diceRoot, "DicePanel", new Vector2(0,-173), new Vector2(810,293)).color = new Color(.09f,.08f,.1f,.98f);
            CreateText(_diceRoot, "LockHint", 19, TextAnchor.MiddleCenter, new Vector2(0,-60),
                new Vector2(730,40), "點骰保留　·　相鄰先可攻擊　·　由左至右結算");

            float startX = -(_combat.PendingActions.Count - 1) * 60f;
            for (int i = 0; i < _combat.PendingActions.Count; i++)
            {
                var face = _combat.PendingActions[i];
                int index = i;
                var locked = _combat.Dice.Locked;
                var button = CreateButton(_diceRoot, "", new Vector2(startX+i*120,-139), new Vector2(92,92), () =>
                {
                    if (!locked.Add(index)) locked.Remove(index);
                    ShowRoll();
                });
                button.image.color = locked.Contains(i) ? new Color(1,.77f,.27f) : Color.gray;
                var icon = CreateImage(button.transform, "Face", Vector2.zero, new Vector2(76,76));
                icon.sprite = LoadSprite("die_" + DieIcons[(int)face]);
                icon.raycastTarget = false;
                CreateText(button.transform, "FaceName", 16, TextAnchor.MiddleCenter, new Vector2(0,-60),
                    new Vector2(110,25), DiceRoller.FaceNameZh(face));
            }

            CreateButton(_diceRoot, "重擲", new Vector2(-280,-266), new Vector2(150,48), () =>
            {
                if (_combat.TryReroll()) ShowRoll();
            }).interactable = !_combat.Dice.RerollUsed && _combat.Dice.Locked.Count < _combat.PendingActions.Count;
            CreateButton(_diceRoot, "依序執行", new Vector2(-95,-266), new Vector2(150,48), () => ChooseTarget(false));
            CreateButton(_diceRoot, "兩劍連擊", new Vector2(95,-266), new Vector2(150,48), () => ChooseTarget(true))
                .interactable = _combat.SwordCount >= 2;
            CreateButton(_diceRoot, "收起", new Vector2(280,-266), new Vector2(150,48), () => BuildDiceButtons());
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

            // loot chance
            if (_combat.IsElite || _combat.IsBoss || Random.value < 0.55f)
            {
                var loot = EquipmentCatalog.RandomLoot(_combat.IsBoss || _progress.NodesCleared > 2);
                _progress.Equip(loot);
                Toast("戰利品：" + loot.NameZh);
            }

            if (n != null) CompleteNode(n);
            else ShowMap();
        }

        void GameOver()
        {
            SetDefaultHudVisible(true);
            _phase = GamePhase.GameOver;
            ClearTemp(_mapRoot);
            ClearTemp(_combatRoot);
            ClearTemp(_eventRoot);
            ClearTemp(_diceRoot);
            _titleText.text = "旅途中斷";
            _hintText.text = "銘兵未歸……再試一次？";
            CreateButton(_mapRoot, "讀取戰前存檔", new Vector2(0, -40), new Vector2(240, 64), () => LoadRun(slot));
            CreateButton(_mapRoot, "回標題", new Vector2(0, -120), new Vector2(240, 56), ShowTitle);
        }
        #endregion
    }
}
