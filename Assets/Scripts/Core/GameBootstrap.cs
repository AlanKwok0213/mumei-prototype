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

        // Combat view
        readonly Dictionary<int, RectTransform> _laneSlots = new Dictionary<int, RectTransform>();
        Image _playerImg;
        Image _enemyImg;
        Image _heldWeapon;
        Image _heldShield;
        Text _playerHpText;
        Text _enemyHpText;

        void Awake()
        {
            Instance = this;
            Application.targetFrameRate = 60;
            music = gameObject.AddComponent<AudioSource>();
            effects = gameObject.AddComponent<AudioSource>();
            music.clip = Resources.Load<AudioClip>("road");
            music.loop = true;
            music.volume = PlayerPrefs.GetFloat("mumei.music", .7f);
            effects.volume = PlayerPrefs.GetFloat("mumei.effects", .8f);
            clickSound = Resources.Load<AudioClip>("pick");
            impactSound = Resources.Load<AudioClip>("impact");
            music.Play();
            _progress = new PlayerProgress();
            BuildUi();
            ShowTitle();
        }

        void Update()
        {
            if (_phase == GamePhase.Combat && !animating)
            {
                float breath = Mathf.Sin(Time.time * 3f) * 3f;
                _playerImg.rectTransform.anchoredPosition = new Vector2(-320 + _combat.Player.Position * 160, 40 + breath);
                _enemyImg.rectTransform.anchoredPosition = new Vector2(-320 + _combat.Enemy.Position * 160, 40 - breath);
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
            Menu(-22, () => LoadRun(PlayerPrefs.GetInt("lastSlot", 1)));
            Menu(-98, () => Slots(false));
            Menu(-174, Settings);
        }

        [System.Serializable]
        class Checkpoint
        {
            public PlayerProgress player;
            public MapGenerator map;
            public int node;
        }

        int slot;
        static string Key(int index) => (Application.isBatchMode ? "mumei.test." : "mumei.run.v1.") + index;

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

        void Slots(bool create)
        {
            Page(2, ShowTitle);
            if (create) Tab("選擇新旅途存檔",320,18,148,23,true,() => {});
            for (int i = 1; i <= 4; i++)
            {
                int index = i;
                bool used = PlayerPrefs.HasKey(Key(index));
                var save = used ? JsonUtility.FromJson<Checkpoint>(PlayerPrefs.GetString(Key(index))) : null;
                int y = 90 + i * 61;
                string detail = used ? $"{save.player.HeroNameZh}　　第 {save.player.CurrentAct} 區　　{save.player.Turns} 步" : "空白";
                var row = Tab($"卷宗 {index}　　　" + detail,320,y,406,49,used,() =>
                {
                    if (!create) { LoadRun(index); return; }
                    slot = index;
                    if (!used) { StartRun(); return; }
                    Panel("出發時會覆蓋原有旅途");
                    Option("確認新旅途", 0, StartRun);
                });
                if (used) Portrait(save.player,143,y,42);
                row.interactable = create || used;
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
            _progress.Portrait = _progress.Portrait.Replace("char_v16_","ashen_");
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
            _progress.HeroNameZh = "無銘";
            originIndex = crest = 0;
            Identity();
        }

        void Appearance(string origin, string weapon)
        {
            _progress.Portrait = "ashen_" + origin;
            var item = EquipmentItem.WoodenBlade();
            item.Id = "starter_" + origin;
            item.NameZh = weapon;
            if (origin == "european") item.UpgradeFace = DieFace.Defense;
            if (origin == "chinese") item.UpgradeFace = DieFace.Move;
            item.DescriptionZh = "故鄉帶來的" + weapon;
            _progress.Inventory.Clear();
            _progress.Equip(item);
            _progress.Inventory.Add(EquipmentItem.Trade(true));
            _progress.Inventory.Add(EquipmentItem.Trade(false));
            Look();
        }

        void Depart(string banner)
        {
            _progress.Banner = banner;
            _progress.Emblem = crest;
            if (string.IsNullOrWhiteSpace(_progress.HeroNameZh)) _progress.HeroNameZh = "無銘";
            NextRegion();
        }

        void NextRegion(string news = "")
        {
            _map = new MapGenerator { News = news, Revive = _progress.CurrentAct > 1 ? _map.Revive : 0 };
            _map.GenerateIsland();
            _currentNodeId = _map.StartId;
            ShowMap();
        }

        void ShowBag()
        {
            ClearTemp(_mapRoot);
            Frame(CreateImage(_mapRoot,"BagPanel",Vector2.zero,new Vector2(1230,640)),"slate");
            var items = _progress.Inventory;
            var equipped = new[] { _progress.Weapon, _progress.Shield, _progress.Job, _progress.Helmet, _progress.Armor };
            string[] labels = { "主手", "副手", "職業", "頭部", "身體" };
            Portrait(_progress,96,180,203);
            CreateText(_mapRoot,"BagTitle",24,TextAnchor.MiddleCenter,new Vector2(-448,258),new Vector2(302,56),_progress.HeroNameZh);
            CreateText(_mapRoot,"GearTitle",22,TextAnchor.MiddleCenter,new Vector2(-195,258),new Vector2(165,56),"穿戴");
            CreateText(_mapRoot,"PackTitle",22,TextAnchor.MiddleCenter,new Vector2(240,258),new Vector2(670,56),"行囊　·　拖到裝備格穿戴，拖回行囊卸下");
            int block = _progress.ArmorBlock + (_progress.HasShield ? _progress.Shield.DefenseBonus : 0);
            CreateText(_mapRoot,"Stats",18,TextAnchor.MiddleCenter,new Vector2(-448,-246),new Vector2(320,60),
                $"攻擊 +{(_progress.HasWeapon ? _progress.Weapon.AttackBonus : 0)}　格擋 +{block}　骰 × {_progress.DiceCount}");
            var hint = CreateText(_mapRoot,"Hint",19,TextAnchor.MiddleCenter,new Vector2(240,-125),new Vector2(680,60),
                "藥師布囊：回復骰　／　守衛銅印：防禦骰");
            int source = -1;
            Text ghost = null;
            for (int i = 0; i < equipped.Length + 12; i++)
            {
                int index = i;
                int k = i - equipped.Length;
                var item = k < 0 ? equipped[i] : k < items.Count ? items[k] : null;
                var pos = k < 0 ? new Vector2(-195,176-i*91) : new Vector2(-12+k%4*168,176-k/4*93);
                string name = item?.NameZh ?? "";
                bool worn = k >= 0 && item != null && System.Array.Exists(equipped,e => e != null && e.Id == item.Id);
                var cell = CreateImage(_mapRoot,"Cell"+i,pos,new Vector2(155,80));
                Frame(cell,k < 0 ? "wine" : worn ? "brass" : "slate");
                if (!string.IsNullOrEmpty(name))
                {
                    var icon = CreateImage(cell.transform,"Insignia",new Vector2(-54,0),new Vector2(40,40));
                    icon.sprite = LoadSprite("gear_" + (item.Id == "starter_japanese" ? "wooden_blade" : item.Id));
                    icon.raycastTarget = false;
                }
                CreateText(cell.transform,"Name",17,TextAnchor.MiddleCenter,new Vector2(19,0),new Vector2(115,77),
                    k < 0 ? labels[i]+"\n"+name : worn ? "已裝備\n"+name : name).raycastTarget = false;
                var trigger = cell.gameObject.AddComponent<EventTrigger>();
                void Bind(EventTriggerType type, UnityEngine.Events.UnityAction<BaseEventData> callback)
                {
                    var entry = new EventTrigger.Entry { eventID = type };
                    entry.callback.AddListener(callback);
                    trigger.triggers.Add(entry);
                }
                Bind(EventTriggerType.PointerEnter, data =>
                {
                    if (source < 0 && !string.IsNullOrEmpty(name)) hint.text = name+"　·　"+item.DescriptionZh;
                });
                Bind(EventTriggerType.BeginDrag, data =>
                {
                    if (string.IsNullOrEmpty(name)) return;
                    source = index;
                    ghost = CreateText(_mapRoot,"Drag",20,TextAnchor.MiddleCenter,pos,new Vector2(180,45),name);
                    ghost.raycastTarget = false;
                });
                Bind(EventTriggerType.Drag, data =>
                {
                    if (ghost != null) ghost.transform.position = ((PointerEventData)data).position;
                });
                Bind(EventTriggerType.EndDrag, data =>
                {
                    if (ghost != null) Destroy(ghost.gameObject);
                    source = -1;
                });
                Bind(EventTriggerType.Drop, data =>
                {
                    if (source < 0 || source == index) return;
                    if (source < equipped.Length)
                    {
                        if (k < 0) return;
                        if (source == 0) _progress.Weapon = EquipmentItem.Fist();
                        if (source == 1) _progress.Shield = null;
                        if (source == 2) _progress.Job = null;
                        if (source == 3) _progress.Helmet = null;
                        if (source == 4) _progress.Armor = null;
                    }
                    else
                    {
                        var moved = items[source-equipped.Length];
                        if (k >= 0)
                        {
                            items.RemoveAt(source-equipped.Length);
                            items.Insert(Mathf.Min(k,items.Count),moved);
                        }
                        else if (index == 0 && moved.IsWeapon || index == 1 && moved.IsShield || index == 2 && moved.IsJob ||
                            index == 3 && moved.IsHelmet || index == 4 && moved.IsArmor)
                            _progress.Equip(moved);
                        else { hint.text = "物品唔適合呢個裝備格"; return; }
                    }
                    ShowBag();
                });
            }
            CreateButton(_mapRoot,"返回地圖",new Vector2(240,-230),new Vector2(210,52),ShowMap);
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
            PlayerPrefs.SetString(Key(slot), JsonUtility.ToJson(new Checkpoint
                { player = _progress, map = _map, node = _currentNodeId }));
            if (!Application.isBatchMode) PlayerPrefs.SetInt("lastSlot", slot);
            PlayerPrefs.Save();
            CreateButton(_mapRoot, $"第 {_progress.CurrentAct} 區・存檔離開", new Vector2(485,-305), new Vector2(240,48), ShowTitle);
        }

        void DrawWorld()
        {
            const float zoom = .56f;
            var here = _map.Nodes[_currentNodeId];
            Vector2 Point(MapNode n) => new Vector2(n.Column,n.Row)*zoom;
            Vector2 At(MapNode n) => Point(n)-Point(here);
            var terrain = CreateImage(_mapRoot,"Island",-Point(here),Vector2.one*3440*zoom);
            terrain.sprite = LoadSprite("world_island");
            terrain.color = _progress.CurrentAct == 1 ? Color.white : _progress.CurrentAct == 2
                ? new Color(.72f,.83f,1) : new Color(1,.69f,.54f);
            var fog = CreateImage(_mapRoot,"Fog",Vector2.zero,new Vector2(1280,720));
            fog.sprite = LoadSprite("world_fog");
            bool spotted = _map.Hunter >= 0 && _map.InSight(here.Id,_map.Hunter);
            var trails = new GameObject("Routes",typeof(RectTransform),typeof(CanvasRenderer)).AddComponent<WorldTrails>();
            trails.transform.SetParent(_mapRoot,false);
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
                    for (float distance=20;distance<length-18;distance+=9)
                    {
                        var dot = CreateImage(_mapRoot,"Trail",Vector2.Lerp(start,end,distance/length),Vector2.one*5);
                        dot.color = new Color(1,.92f,.61f);
                        dot.raycastTarget = false;
                    }
                }
            }
            foreach (var n in _map.Nodes)
            {
                var pos = At(n);
                if (Mathf.Abs(pos.x)>607 || Mathf.Abs(pos.y)>258) continue;
                bool boss = spotted && n.Id == _map.Hunter;
                bool hero = _map.Revive == 0 && n.Id == _map.Hero && _map.InSight(here.Id,n.Id);
                string label = boss ? (_progress.CurrentAct==3 ? "魔王" : "世界頭目") :
                    n==here ? "目前位置" : !n.Reachable ? "" : n.Cleared ? "· 已探索" : n.TitleZh;
                if (hero) label += " 勇者";
                if (boss || n.Available || n==here)
                {
                    var glow = CreateImage(_mapRoot,"Beacon",pos,Vector2.one*(boss ? 105 : 81));
                    glow.sprite = LoadSprite("world_halo");
                    glow.color = boss ? new Color(1,.12f,.04f) : n==here ? Color.cyan : new Color(1,.84f,.43f);
                    glow.raycastTarget = false;
                }
                string icon = boss ? "boss_dragon_close" : !n.Reachable ? "unknown" :
                    n.Id==_map.StartId ? "start" : n.Type.ToString().ToLowerInvariant();
                var button = CreateButton(_mapRoot,label,pos,Vector2.one*(boss ? 61 : n.Available ? 53 : 42),()=>OnClickNode(n.Id));
                button.image.type = Image.Type.Simple;
                button.image.sprite = LoadSprite("world_badge_"+icon);
                button.image.preserveAspect = true;
                button.interactable = n.Available;
                if (!n.Available) button.transition = Selectable.Transition.None;
                button.image.color = n.Reachable ? Color.white : new Color(.75f,.78f,.84f,.7f);
                var text = button.GetComponentInChildren<Text>();
                text.rectTransform.sizeDelta = new Vector2(136,24);
                text.rectTransform.anchoredPosition = new Vector2(0,-35);
                text.fontSize = 15;
                text.fontStyle = FontStyle.Bold;
                if (boss) text.color = new Color(1,.54f,.35f);
                if (n != here) continue;
                string role = _progress.Portrait.EndsWith("japanese") ? "samurai" :
                    _progress.Portrait.EndsWith("european") ? "knight" : "general";
                var flag = CreateImage(button.transform,"Pennant",new Vector2(23,34),new Vector2(100,100));
                flag.sprite = LoadSprite("world_player_pennant_white_"+role);
                flag.preserveAspect = true;
                flag.raycastTarget = false;
            }
            Frame(CreateImage(_mapRoot,"Ribbon",new Vector2(0,321),new Vector2(1250,59)),"slate");
            string warning = spotted ? "頭目進入視野！" : _map.Day<8 ? $"頭目倒數　{8-_map.Day}" : "頭目正在追蹤";
            CreateText(_mapRoot,"Region",22,TextAnchor.MiddleLeft,new Vector2(-445,321),new Vector2(285,44),RegionName);
            var status = CreateText(_mapRoot,"Turns",20,TextAnchor.MiddleCenter,new Vector2(0,321),new Vector2(430,45),$"第 {_map.Day} 回合　｜　{warning}");
            if (spotted) status.color = new Color(1,.49f,.34f);
            CreateText(_mapRoot,"Vitals",18,TextAnchor.MiddleRight,new Vector2(417,321),new Vector2(350,40),
                $"生命 {_progress.Hp}/{_progress.MaxHp}　金 {_progress.Gold}　信用 {_progress.Credit}");
            var heroState = _map.Revive>0 ? $"勇者復活：{_map.Revive}" : _progress.Credit<30 ? "勇者追殺中" :
                _map.Hunter<0 ? "勇者探索中" : _progress.CurrentAct==3 ? "勇者守望中" : "勇者正追擊頭目";
            Frame(CreateImage(_mapRoot,"MapHint",new Vector2(-30,-305),new Vector2(685,48)),"slate");
            CreateText(_mapRoot,"News",17,TextAnchor.MiddleCenter,new Vector2(-30,-305),new Vector2(660,43),
                heroState+"　｜　"+(!string.IsNullOrEmpty(_map.News) ? _map.News : "選擇金光盾徽移動，每步一回合"));
            CreateButton(_mapRoot,"行囊",new Vector2(-490,-305),new Vector2(180,48),ShowBag);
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
                var b = CreateButton(_mapRoot, label, At(n), new Vector2(146,70), () => OnClickNode(n.Id));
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
                    var flag = new GameObject("Swallowtail").AddComponent<Swallowtail>();
                    flag.transform.SetParent(b.transform,false);
                    flag.rectTransform.anchoredPosition = new Vector2(-48,0);
                    flag.raycastTarget = false;
                    DrawStandard(b.transform,new Vector2(50,0),30);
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
            CreateButton(_mapRoot,"行囊",new Vector2(-490,-305),new Vector2(180,48),ShowBag);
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
            CreateButton(_mapRoot, "襲擊商人（信用 −45）", new Vector2(0,-162), new Vector2(320,50), () =>
            {
                _progress.Credit = Mathf.Max(0, _progress.Credit - 45);
                fightingMerchant = true;
                StartCombat(false, false, "bg_ruins");
            });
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
            foreach (bool helm in new[] { true, false })
            {
                var armor = EquipmentItem.Armor(helm);
                CreateButton(_mapRoot,armor.NameZh+" (10金)",new Vector2(helm ? -140 : 140,158),new Vector2(240,56),() =>
                {
                    if (_progress.Gold < 10) { Toast("金幣不足"); return; }
                    _progress.Gold -= 10;
                    _progress.Equip(armor);
                    CompleteNode(n);
                });
            }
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
            SetBg("arena_"+_progress.CurrentAct);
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
                _progress.Credit = Mathf.Min(100, _progress.Credit + 5);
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
        string RegionName => _progress.CurrentAct == 1 ? "壹 · 灰林渡口" : _progress.CurrentAct == 2 ? "貳 · 寒鐘城" : "叁 · 熔火王庭";

        void StartCombat(bool elite, bool boss, string bg)
        {
            SetDefaultHudVisible(false);
            _phase = GamePhase.Combat;
            ClearTemp(_mapRoot);
            ClearTemp(_eventRoot);
            ClearTemp(_combatRoot);
            ClearTemp(_diceRoot);
            SetBg("arena_"+_progress.CurrentAct);
            _titleText.text = boss ? "頭目戰" : elite ? "精銳戰" : "戰鬥";

            // Lane slots visual
            for (int i = 0; i < ActionResolver.LaneSize; i++)
            {
                var slot = CreateImage(_combatRoot, "Slot" + i, new Vector2(-320 + i * 160, -96), new Vector2(150, 33));
                slot.sprite = LoadSprite("footshade");
                _laneSlots[i] = slot.rectTransform;
            }

            _playerImg = CreateImage(_combatRoot, "Player", new Vector2(-160, 40), new Vector2(180, 275));
            _enemyImg = CreateImage(_combatRoot, "Enemy", new Vector2(160, 40), new Vector2(180, 275));
            foreach (int x in new[]{-400,400})
                Frame(CreateImage(_combatRoot,"Vitals",new Vector2(x,286),new Vector2(448,68)),"slate");
            _playerHpText = CreateText(_combatRoot, "PHP", 20, TextAnchor.MiddleCenter, new Vector2(-400, 290), new Vector2(440, 50), "");
            _enemyHpText = CreateText(_combatRoot, "EHP", 20, TextAnchor.MiddleCenter, new Vector2(400, 290), new Vector2(440, 50), "");

            _combat.OnCombatEnded = null;
            _combat.StartCombat(_progress, elite, boss, LoadSprite);
            if (fightingHero)
            {
                _combat.Enemy.NameZh = "誓劍勇者";
                _combat.Enemy.IdleSprite = LoadSprite("knight_portrait");
                _combat.Enemy.AttackPower = 6;
            }
            else if (fightingMerchant)
            {
                _combat.Enemy.NameZh = "流浪商人";
                _combat.Enemy.IdleSprite = LoadSprite("char_v16_european");
            }
            else if (boss)
            {
                bool final = _progress.CurrentAct == 3;
                _combat.Enemy.NameZh = final ? "魔王・吞兵王" : _progress.CurrentAct == 2 ? "葬鐘守將" : "灰林獵首";
                _enemyImg.rectTransform.sizeDelta = new Vector2(225,275);
                _enemyImg.color = final ? new Color(1,.53f,.42f) : new Color(.76f,.82f,.95f);
            }
            else
            {
                _combat.Enemy.NameZh = elite ? (_progress.CurrentAct == 1 ? "林地鐵衛" : _progress.CurrentAct == 2 ? "守鐘騎士" : "王庭禁衛")
                    : (_progress.CurrentAct == 1 ? "灰林野盜" : _progress.CurrentAct == 2 ? "霜港逃兵" : "燼土掠奪者");
                _enemyImg.color = elite ? new Color(.73f,.85f,1) : new Color(1,.75f,.64f);
            }
            _playerImg.preserveAspect = true;
            if (_progress.AshHood) _playerImg.color = new Color(.72f,.77f,.84f);
            if (_combat.Player.IdleSprite != null) _playerImg.sprite = _combat.Player.IdleSprite;
            Dress(_playerImg,_progress);
            _heldWeapon = null;
            _heldShield = null;
            foreach (Image piece in _playerImg.GetComponentsInChildren<Image>())
            {
                if (piece.name.StartsWith("held_")) _heldWeapon = piece;
                if (piece.name == "worn_round_shield") _heldShield = piece;
            }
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
            if (_heldWeapon) _heldWeapon.enabled = _progress.HasWeapon;
            if (_heldShield) _heldShield.enabled = _progress.HasShield;
            void Health(Text label,FighterActor actor)
            {
                var bar = label.transform.Find("Health");
                if (bar == null)
                {
                    var fill = CreateImage(label.transform,"Health",new Vector2(-204,-20),new Vector2(408,5));
                    fill.color = actor.IsPlayer ? new Color(.91f,.72f,.38f) : new Color(.91f,.37f,.27f);
                    fill.rectTransform.pivot = new Vector2(0,.5f);
                    bar = fill.transform;
                }
                bar.localScale = new Vector3((float)actor.Hp/actor.MaxHp,1,1);
            }
            Health(_playerHpText,_combat.Player);
            Health(_enemyHpText,_combat.Enemy);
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
                image.sprite = LoadSprite("injury_" + part);
                if (actor.Missing(part))
                {
                    image.color = Color.black;
                    if (targeting) image.GetComponent<Button>().interactable = false;
                    return;
                }
                image.color = wounds == 0 ? new Color(.18f,.55f,.42f) :
                    wounds == 1 ? new Color(.85f,.56f,.14f) : new Color(.73f,.18f,.14f);
            }
            float scale = targeting ? 1f : .43f;
            float center = targeting ? 0 : 145;
            Part(BodyPart.Head, 0, center + 111*scale, 62*scale, 54*scale);
            Part(BodyPart.Torso, 0, center + 24*scale, 84*scale, 108*scale);
            Part(BodyPart.RightArm, -78*scale, center + 17*scale, 62*scale, 106*scale);
            Part(BodyPart.LeftArm, 78*scale, center + 17*scale, 62*scale, 106*scale);
            Part(BodyPart.Legs, 0, center - 91*scale, 78*scale, 110*scale);
        }

        void ResolveRound(BodyPart target, bool combo)
        {
            if (!animating) StartCoroutine(PlayRound(target, combo));
        }

        System.Collections.IEnumerator PlayRound(BodyPart target, bool combo)
        {
            animating = true;
            ClearTemp(_diceRoot);
            var a = _playerImg.rectTransform.anchoredPosition;
            var b = _enemyImg.rectTransform.anchoredPosition;
            int hp = _combat.Player.Hp, enemyHp = _combat.Enemy.Hp;
            bool strike = _combat.NeedsTarget;
            bool guard = _combat.PendingActions.Contains(DieFace.Defense);
            _combat.ResolvePlayerActionsInOrder(target, combo);
            bool hit = enemyHp > _combat.Enemy.Hp;
            bool hurt = hp > _combat.Player.Hp;
            if (hit || hurt) effects.PlayOneShot(impactSound);
            var slash = hit ? CreateImage(_combatRoot,"Slash",b,new Vector2(190,190)) : null;
            var tint = _playerImg.color;
            var enemyTint = _enemyImg.color;
            var rest = _heldWeapon ? _heldWeapon.rectTransform.localRotation : Quaternion.identity;
            Text Damage(Vector2 pos,int loss)
            {
                if (loss <= 0) return null;
                var number = CreateText(_combatRoot,"Damage",36,TextAnchor.MiddleCenter,pos,new Vector2(150,64),"−"+loss);
                number.color = new Color(1,.82f,.45f);
                number.fontStyle = FontStyle.Bold;
                return number;
            }
            var dealt = Damage(b,enemyHp-_combat.Enemy.Hp);
            var received = Damage(a,hp-_combat.Player.Hp);
            for (int i = 1; i <= 7; i++)
            {
                float t = i / 7f;
                float pulse = Mathf.Sin(t * Mathf.PI);
                if (strike && _heldWeapon) _heldWeapon.rectTransform.localRotation = rest * Quaternion.Euler(0,0,100*pulse);
                if (guard && _heldShield) _heldShield.rectTransform.localScale = Vector3.one*(1+.17f*pulse);
                if (dealt) dealt.rectTransform.anchoredPosition = b + Vector2.up*(90+65*t);
                if (received) received.rectTransform.anchoredPosition = a + Vector2.up*(90+65*t);
                Vector2 direction = (b-a).normalized;
                _playerImg.rectTransform.anchoredPosition = Vector2.Lerp(a,new Vector2(-320+160*_combat.Player.Position,40),t)
                    + direction * pulse * (strike ? 55 : hurt ? -15 : 0);
                _enemyImg.rectTransform.anchoredPosition = Vector2.Lerp(b,new Vector2(-320+160*_combat.Enemy.Position,40),t)
                    + direction * pulse * (hit ? 22 : hurt ? -40 : 0);
                _playerImg.color = Color.Lerp(tint,hurt ? Color.red : guard ? Color.cyan : tint,pulse);
                _enemyImg.color = Color.Lerp(enemyTint,Color.red,hit ? pulse : 0);
                if (slash) slash.sprite = LoadSprite($"Slash/frame_{i:00}");
                if (!_combat.Enemy.IsAlive) _enemyImg.rectTransform.localRotation = Quaternion.Euler(0,0,-85*t);
                if (!_combat.Player.IsAlive) _playerImg.rectTransform.localRotation = Quaternion.Euler(0,0,85*t);
                yield return new WaitForSeconds(.045f);
            }
            if (slash) Destroy(slash.gameObject);
            if (dealt) Destroy(dealt.gameObject);
            if (received) Destroy(received.gameObject);
            if (_heldWeapon) _heldWeapon.rectTransform.localRotation = rest;
            animating = false;
            if (_combat.Phase == CombatPhase.CheckEnd) { OnCombatEnded(); yield break; }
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
            Frame(CreateImage(_diceRoot, "Aim", Vector2.zero, new Vector2(310, 480)),"slate");
            CreateText(_diceRoot, "AimTitle", 22, TextAnchor.MiddleCenter, new Vector2(0,183),
                new Vector2(300,40), combo ? "連擊 · 命中率" : "瞄準 · 命中率");
            DrawBody(_combat.Enemy, 0, true, combo);
            CreateButton(_diceRoot, "返回骰盤", new Vector2(0,-193), new Vector2(155,44), ShowRoll);
        }

        void BuildDiceButtons(bool popup = false)
        {
            ClearTemp(_diceRoot);
            foreach (int x in new[]{-546,546})
                Frame(CreateImage(_diceRoot,"Condition",new Vector2(x,145),new Vector2(116,151)),"slate");
            DrawBody(_combat.Player, -546);
            DrawBody(_combat.Enemy, 546);
            Frame(CreateImage(_diceRoot,"RoundFrame",new Vector2(0,290),new Vector2(260,64)),"brass");
            CreateText(_diceRoot, "Round", 26, TextAnchor.MiddleCenter, new Vector2(0,290),
                new Vector2(250,55), "第 " + _combat.Round + " 回合");
            Frame(CreateImage(_diceRoot,"Forecast",new Vector2(0,232),new Vector2(_combat.SpecialReady ? 425 : 210,40)),_combat.SpecialReady ? "wine" : "slate");
            var intent = CreateText(_diceRoot,"Intent",18,TextAnchor.MiddleCenter,new Vector2(0,232),new Vector2(480,38),
                _combat.SpecialReady ? "危險　"+_combat.Intent+"　·　防禦或拉開距離" : RegionName);
            if (_combat.SpecialReady) intent.color = new Color(1,.58f,.37f);
            if (popup) return;
            var lines = _combat.LogZh.Split('\n');
            CreateText(_diceRoot, "LastAction", 18, TextAnchor.MiddleCenter, new Vector2(0,-132),
                new Vector2(930,60), string.Join("\n", lines, 0, Mathf.Min(2, lines.Length)));
            CreateButton(_diceRoot, "裝備", new Vector2(-210,-250), new Vector2(140,52), () =>
            {
                BuildDiceButtons(true);
                CreateImage(_diceRoot, "Gear", Vector2.zero, new Vector2(580,320)).color = new Color(.1f,.1f,.13f,.98f);
                CreateText(_diceRoot, "Items", 22, TextAnchor.MiddleCenter, Vector2.zero, new Vector2(530,240),
                    "武器：" + _progress.Weapon.NameZh + "　盾：" + (_progress.HasShield ? _progress.Shield.NameZh : "無") +
                    "\n職業：" + (_progress.HasJob ? _progress.Job.NameZh : "平民") +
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
            bool firstRoll = _combat.Phase == CombatPhase.PlayerRoll;
            if (firstRoll) _combat.BeginPlayerRoll();
            DrawRoll(firstRoll);
        }

        Sprite[] diceArt;
        AudioClip diceClack;

        void DrawRoll(bool animate)
        {
            if (diceArt == null)
            {
                diceArt = System.Array.ConvertAll(DieIcons, key => LoadSprite("rune_" + key));
                diceClack = Resources.Load<AudioClip>("dice_clack");
            }
            BuildDiceButtons(true);
            var panel = CreateImage(_diceRoot, "DicePanel", new Vector2(0,-188), new Vector2(690,260));
            Frame(panel,"slate");
            var rolling = new List<Image>();

            float startX = -(_combat.PendingActions.Count - 1) * 60f;
            for (int i = 0; i < _combat.PendingActions.Count; i++)
            {
                var face = _combat.PendingActions[i];
                int index = i;
                var locked = _combat.Dice.Locked;
                var button = CreateButton(panel.transform, "", new Vector2(startX+i*120,46), new Vector2(96,96), () =>
                {
                    if (!locked.Add(index)) locked.Remove(index);
                    ShowRoll();
                });
                button.name = "Die_" + i;
                button.transition = Selectable.Transition.None;
                button.image.sprite = diceArt[(int)face];
                string source = i<3 ? "base" : i==3 && _combat.Dice.WeaponFace.HasValue ? "weapon" : "job";
                Badge(source, new Vector2(0,-48));
                if (locked.Contains(i)) Badge("lock", new Vector2(38,38));
                else if (animate) rolling.Add(button.image);

                void Badge(string key, Vector2 position)
                {
                    var badge = CreateImage(button.transform,key,position,Vector2.one*34);
                    badge.sprite = LoadSprite("rune_"+key);
                    badge.raycastTarget = false;
                }
            }

            Button Control(string label,string key,float x,UnityEngine.Events.UnityAction click)
            {
                var b = CreateButton(panel.transform,"",new Vector2(x,-71),Vector2.one*66,click);
                b.name = "Btn_"+label;
                b.image.sprite = LoadSprite("rune_"+key);
                var colors = b.colors;
                colors.fadeDuration = 0;
                b.colors = colors;
                return b;
            }
            Control("重擲","roll",-180, () =>
            {
                if (_combat.TryReroll()) DrawRoll(true);
            }).interactable = !_combat.Dice.RerollUsed && _combat.Dice.Locked.Count < _combat.PendingActions.Count;
            Control("依序執行","play",-60, () => ChooseTarget(false));
            Control("兩劍連擊","combo",60, () => ChooseTarget(true))
                .interactable = _combat.SwordCount >= 2;
            Control("收起","close",180, () => BuildDiceButtons());
            if (rolling.Count > 0) StartCoroutine(TossDice(panel.gameObject.AddComponent<CanvasGroup>(),rolling));
        }

        System.Collections.IEnumerator TossDice(CanvasGroup tray,List<Image> dice)
        {
            tray.interactable = false;
            var results = dice.ConvertAll(d => d.sprite);
            var slots = dice.ConvertAll(d => d.rectTransform.anchoredPosition);
            int landed = 0;
            for (float elapsed=0; tray; elapsed+=Time.unscaledDeltaTime)
            {
                for (int i=0;i<dice.Count;i++)
                {
                    float t = Mathf.Clamp01((elapsed-i*.055f)/.52f);
                    var rect = dice[i].rectTransform;
                    float bounce = Mathf.Abs(Mathf.Sin(t*Mathf.PI*2))*(1-t);
                    rect.anchoredPosition = slots[i]+new Vector2(-30*(1-t),95*bounce);
                    rect.localRotation = Quaternion.Euler(0,0,(i%2==0 ? 1 : -1)*270*(1-t)*(1-t));
                    rect.localScale = new Vector3(1-.42f*Mathf.Abs(Mathf.Sin(4*Mathf.PI*t)),1+.12f*bounce,1);
                    dice[i].sprite = t<.78f ? diceArt[(i+(int)(t*10))%diceArt.Length] : results[i];
                    if (i==landed && t>=.5f)
                    {
                        effects.PlayOneShot(diceClack,.65f);
                        landed++;
                    }
                }
                if (elapsed>=.52f+(dice.Count-1)*.055f)
                {
                    tray.interactable = true;
                    yield break;
                }
                yield return null;
            }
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

            if (fightingHero)
            {
                _map.Revive = Random.Range(4,9);
                fightingHero = false;
                if (n.Cleared) ShowMap();
                else EnterNode(n);
                return;
            }
            if (!fightingMerchant && !_combat.IsBoss)
                _progress.Credit = Mathf.Min(100, _progress.Credit + (_combat.IsElite ? 12 : 6));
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
