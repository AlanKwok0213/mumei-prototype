using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Events;
using UnityEngine.UI;

namespace Mumei
{
    public partial class GameBootstrap
    {
        static readonly Color Ink = new Color(.18f, .11f, .07f);
        static readonly Color GoldText = new Color(.96f, .84f, .54f);
        static readonly Color CreamText = new Color(.93f, .89f, .82f);
        static readonly Dictionary<string, Sprite> _uiSpriteCache = new Dictionary<string, Sprite>();

        static readonly string[] Crests = { "黑面白瞳", "斷鐐之印", "殘月", "灰燼之翼", "孤星", "稜石", "金花" };
        static readonly string[] HairNames = { "剃光", "亂髮", "粗髻", "長鬃" };
        static readonly string[] BeardNames = { "無鬚", "胡碴", "絡腮", "編鬚" };
        static readonly string[] SkinNames = { "蒼白", "常色", "古銅", "深褐" };
        static readonly string[] ScarNames = { "無疤", "頰斬", "貫眼", "烙印" };

        static readonly string[] Q1Options =
        {
            "鐵匠學徒（生命 +4 · 攻擊堅韌）",
            "邊境斥候（信用 +10 · 攜帶繃帶）",
            "江湖郎中（藥師布囊 · 信用 +5）",
            "逃亡死士（拳擊 +1 · 信用 -10）"
        };
        static readonly string[] Q2Options =
        {
            "私藏銘兵（初始金幣 +6 · 信用 -5）",
            "頂撞領主（生命 +4 · 信用 +5）",
            "劫糧救災（信用 +15 · 金幣 +2）",
            "冤獄頂罪（生命 +6 · 初始金幣 +4）"
        };
        static readonly string[] Q3Options =
        {
            "赤手擊倒獄卒（空手拳擊傷害 +1）",
            "偷走鑰匙潛逃（初始金幣 +8）",
            "扯斷鐵鐐衝出火海（生命 +4 · 信用 +5）"
        };

        int crest;
        AudioSource music, effects;
        AudioClip clickSound, impactSound;
        static readonly Color[] Dyes = { new Color(.58f, .11f, .14f), new Color(.12f, .30f, .52f), new Color(.16f, .40f, .28f), new Color(.32f, .20f, .44f) };
        static readonly Color[] Metals = { new Color(.10f, .11f, .16f), new Color(.96f, .78f, .38f), new Color(.94f, .94f, .96f) };

        public static Sprite LoadUiSprite(string key)
        {
            if (string.IsNullOrEmpty(key)) return null;
            if (_uiSpriteCache.TryGetValue(key, out var cached) && cached != null) return cached;
            var sp = Resources.Load<Sprite>("Sprites/UI/" + key);
            if (sp == null)
            {
                var tex = Resources.Load<Texture2D>("Sprites/UI/" + key);
                if (tex != null)
                {
                    Vector4 border = Vector4.zero;
                    if (key.StartsWith("ui_card_")) border = new Vector4(14, 14, 14, 14);
                    if (key == "ui_panel_slate" || key == "ui_panel_parchment" || key == "ui_panel_leather") border = new Vector4(36, 36, 36, 36);
                    else if (key.StartsWith("ui_btn_")) border = new Vector4(28, 16, 28, 16);
                    else if (key == "ui_hp_frame_ornate") border = new Vector4(44, 12, 44, 12);
                    sp = Sprite.Create(tex, new Rect(0, 0, tex.width, tex.height), new Vector2(0.5f, 0.5f), 100f, 0, SpriteMeshType.FullRect, border);
                    sp.name = key;
                }
            }
            if (sp != null) _uiSpriteCache[key] = sp;
            return sp;
        }

        void OrnatePanel(Image image, string kind = "parchment")
        {
            string key = kind == "leather" ? "ui_panel_leather"
                : kind == "slate" ? "ui_panel_slate"
                : "ui_panel_parchment";
            var sp = LoadUiSprite(key) ?? LoadUiSprite("ui_panel_slate");
            if (sp != null)
            {
                image.sprite = sp;
                image.type = Image.Type.Simple;
                image.preserveAspect = false;
                image.color = Color.white;
            }
            else Frame(image, "vellum");
        }

        void StyleParchmentLabel(Text text, bool emphasize = false)
        {
            if (text == null) return;
            text.color = emphasize ? new Color(.42f, .22f, .10f) : Ink;
            var outline = text.GetComponent<Outline>();
            if (outline != null)
            {
                outline.enabled = false;
            }
        }

        void StyleParchmentButton(Button button, string kind = "parchment")
        {
            if (button == null) return;
            OrnateButton(button.image, kind);
            var text = button.GetComponentInChildren<Text>();
            StyleParchmentLabel(text, kind == "crimson");
        }

        /// <summary>Warm title landscape + parchment dialog plate for shop / ending / simple overlays.</summary>
        bool _changingPage;

        UnityAction Navigate(UnityAction open) => () =>
        {
            if (_changingPage) return;
            if (PlayerPrefs.GetInt("mumei.motion", 1) == 0) open();
            else StartCoroutine(FadePage(open));
        };

        System.Collections.IEnumerator FadePage(UnityAction open)
        {
            var curtain = CreateImage(_canvas.transform, "PageCurtain", Vector2.zero, Vector2.zero);
            var rect = curtain.rectTransform;
            rect.anchorMin = Vector2.zero;
            rect.anchorMax = Vector2.one;
            rect.offsetMin = rect.offsetMax = Vector2.zero;
            curtain.raycastTarget = true;
            _changingPage = true;
            try
            {
                yield return Fade(0, 1, .16f);
                open();
                rect.SetAsLastSibling();
                yield return null;
                yield return Fade(1, 0, .26f);
            }
            finally
            {
                _changingPage = false;
                if (curtain) Destroy(curtain.gameObject);
            }

            System.Collections.IEnumerator Fade(float from, float to, float duration)
            {
                for (float elapsed = 0; elapsed < duration; elapsed += Time.unscaledDeltaTime)
                {
                    curtain.color = new Color(.035f, .026f, .032f, Mathf.SmoothStep(from, to, elapsed / duration));
                    yield return null;
                }
                curtain.color = new Color(.035f, .026f, .032f, to);
            }
        }

        void PaintedBackdrop(string name, bool town = false, float veilOpacity = .58f, string artwork = null)
        {
            var art = new GameObject(name, typeof(RawImage)).GetComponent<RawImage>();
            art.transform.SetParent(_mapRoot, false);
            art.rectTransform.sizeDelta = new Vector2(1280, 720);
            art.texture = Resources.Load<Texture2D>(artwork ?? (town ? "MarketSquare" : "DawnValley"));
            art.raycastTarget = false;
            var veil = CreateImage(_mapRoot, name + "Veil", Vector2.zero, art.rectTransform.sizeDelta);
            veil.color = new Color(.08f, .10f, .15f, veilOpacity);
            veil.raycastTarget = false;
        }

        Image ParchmentScene(string heading, Vector2 panelSize, bool town = false)
        {
            ClearTemp(_mapRoot);
            PaintedBackdrop("ParchBg", town);
            var panel = CreateImage(_mapRoot, "ParchPanel", Vector2.zero, panelSize);
            OrnatePanel(panel, "parchment");
            if (!string.IsNullOrEmpty(heading))
            {
                var t = CreateText(_mapRoot, "ParchHeading", 28, TextAnchor.MiddleCenter, new Vector2(0, panelSize.y * 0.38f), new Vector2(panelSize.x - 80f, 48), heading);
                StyleParchmentLabel(t, true);
            }
            return panel;
        }

        void OrnateButton(Image image, string kind = "iron")
        {
            string key = kind == "crimson" ? "ui_btn_crimson" : kind == "parchment" ? "ui_btn_parchment" : "ui_btn_iron";
            var sp = LoadUiSprite(key);
            if (sp != null)
            {
                image.sprite = sp;
                image.type = Image.Type.Simple;
                image.preserveAspect = false;
                image.color = Color.white;
            }
            else Frame(image, kind == "crimson" ? "wine" : "vellum");
        }

        Button CreateOrnateIconButton(Transform parent, string label, string btnStyle, string iconKey, Vector2 pos, Vector2 size, UnityAction click)
        {
            var b = CreateButton(parent, label, pos, size, click);
            OrnateButton(b.image, btnStyle);
            var t = b.GetComponentInChildren<Text>();
            t.fontSize = 18;
            StyleParchmentLabel(t, btnStyle == "crimson");
            if (!string.IsNullOrEmpty(iconKey))
            {
                var sp = LoadUiSprite(iconKey);
                if (sp != null)
                {
                    float icoH = Mathf.Min(size.y - 16f, 36f);
                    var ico = CreateImage(b.transform, "Icon", new Vector2(-size.x * 0.5f + 30f, 0), new Vector2(icoH, icoH));
                    ico.sprite = sp;
                    ico.preserveAspect = true;
                    ico.raycastTarget = false;
                    t.rectTransform.anchoredPosition = new Vector2(14f, 0);
                }
            }
            return b;
        }

        static Vector2 AtPage(float x, float y) => new Vector2(x * 2 - 640, 360 - y * 2);

        void Page(int number, UnityAction back, UnityAction next = null)
        {
            ClearTemp(_mapRoot);
            PaintedBackdrop("V16_" + number);
            var panel = CreateImage(_mapRoot, "MenuPanel", new Vector2(0, 4), new Vector2(920, 690));
            OrnatePanel(panel, "parchment");
            panel.raycastTarget = false;
            var backBtn = CreateButton(_mapRoot, "返回", AtPage(67, 328), new Vector2(164, 60), Navigate(back));
            MakeBackIconButton(backBtn);
            if (next != null)
            {
                var nextBtn = CreateButton(_mapRoot, number == 6 ? "出發" : "下一步", AtPage(573, 330), new Vector2(164, 60), Navigate(next));
                if (number == 6) StyleParchmentButton(nextBtn, "crimson");
                else MakeStepIcon(nextBtn, true);
            }
        }

        Button Hotspot(string name, int x, int y, int w, int h, UnityAction click)
        {
            var button = CreateButton(_mapRoot, name, AtPage(x, y), new Vector2(2 * w, 2 * h), click);
            button.image.sprite = null;
            button.image.type = Image.Type.Simple;
            button.image.color = Color.clear;
            button.GetComponentInChildren<Text>().text = "";
            return button;
        }

        Button Tab(string label, int x, int y, int w, int h, bool selected, UnityAction click)
        {
            var b = CreateButton(_mapRoot, label, AtPage(x, y), new Vector2(2 * w, 2 * h), click);
            OrnateButton(b.image, selected ? "crimson" : "parchment");
            var text = b.GetComponentInChildren<Text>();
            text.fontSize = 20;
            StyleParchmentLabel(text, selected);
            return b;
        }

        Text Caption(string value, int x, int y, int width, bool light = false)
        {
            var t = CreateText(_mapRoot, "Caption", 19, TextAnchor.MiddleCenter, AtPage(x, y), new Vector2(2 * width, 38), value);
            t.supportRichText = false;
            t.raycastTarget = false;
            t.GetComponent<Outline>().enabled = light;
            t.color = light ? Color.white : Ink;
            return t;
        }

        void Portrait(PlayerProgress player, int x, int y, int height)
        {
            float scale = (2f * height) / 360f;
            var rig = HumanoidPaperDollRig.Create(_mapRoot, "SlotRig", AtPage(x, y) - new Vector2(0, height * 0.9f), scale);
            rig.ApplyPlayer(player);
        }

        void DrawStandard(Transform parent, Vector2 pos, float width)
        {
            var cloth = CreateImage(parent, "Standard", pos, new Vector2(width, width * 1.5625f));
            cloth.sprite = LoadSprite("standard_" + Mathf.Clamp(_progress.FlagShape, 0, 2));
            cloth.color = Dyes[Mathf.Clamp(_progress.FlagColor, 0, Dyes.Length - 1)];
            cloth.raycastTarget = false;
            var mark = CreateImage(cloth.transform, "Crest", new Vector2(0, width * .12f), Vector2.one * width * .52f);
            mark.sprite = LoadSprite("crest_" + Mathf.Clamp(_progress.Emblem, 0, Crests.Length - 1));
            mark.color = Metals[Mathf.Clamp(_progress.EmblemColor, 0, Metals.Length - 1)];
            mark.raycastTarget = false;
        }

        void Dress(Image image, PlayerProgress player) { }

        static void ApplyPreferences()
        {
            AudioListener.volume = PlayerPrefs.GetInt("mumei.mute", 0) == 1 ? 0 : PlayerPrefs.GetFloat("mumei.master", 1f);
            Application.targetFrameRate = PlayerPrefs.GetInt("mumei.fps", 60);
            if (PlayerPrefs.HasKey("mumei.vsync"))
                QualitySettings.vSyncCount = PlayerPrefs.GetInt("mumei.vsync");
        }

        void Settings()
        {
            Page(3, () => { PlayerPrefs.Save(); ShowTitle(); });
            var settingsTitle = Caption("設定", 320, 28, 160, false);
            StyleParchmentLabel(settingsTitle, true);
            settingsTitle.fontSize = 28;
            void Volume(int y, string key, float initial)
            {
                var track = CreateImage(_mapRoot, key, AtPage(370, y), new Vector2(340, 32));
                track.color = Color.clear;
                var bar = CreateImage(track.transform, "Track", Vector2.zero, new Vector2(340, 6));
                bar.color = new Color(.28f, .24f, .20f);
                var fill = CreateImage(bar.transform, "VolumeFill", Vector2.zero, Vector2.zero);
                fill.color = new Color(1f, .78f, .38f);
                fill.raycastTarget = false;
                var knob = CreateImage(track.transform, "Handle", Vector2.zero, new Vector2(28, 28));
                var knobSp = LoadUiSprite("ui_slider_knob");
                if (knobSp != null) { knob.sprite = knobSp; knob.preserveAspect = true; knob.color = Color.white; }
                else knob.color = new Color(.78f, .58f, .22f);
                var slider = track.gameObject.AddComponent<Slider>();
                slider.handleRect = knob.rectTransform;
                slider.fillRect = fill.rectTransform;
                slider.targetGraphic = knob;
                slider.value = PlayerPrefs.GetFloat(key, initial);
                var value = Caption($"{Mathf.RoundToInt(slider.value * 100)}%", 478, y, 50);
                slider.onValueChanged.AddListener(v =>
                {
                    value.text = $"{Mathf.RoundToInt(v * 100)}%";
                    PlayerPrefs.SetFloat(key, v);
                    if (key == "mumei.effects") effects.volume = v;
                    else if (key == "mumei.music") music.volume = v;
                    else if (key == "mumei.master") ApplyPreferences();
                    else _mapRoot.Find("MenuPanel").GetComponent<Image>().color = new Color(1, 1, 1, PanelOpacity());
                });
            }
            void Row(int y, string label, string icon)
            {
                PutPageIcon(_mapRoot, "Setting_" + icon, icon, AtPage(150, y), 38);
                var name = Caption(label, 209, y, 82);
                name.alignment = TextAnchor.MiddleLeft;
                StyleParchmentLabel(name, true);
                var line = CreateImage(_mapRoot, "Divider", AtPage(320, y + 13), new Vector2(790, 1.5f));
                line.color = new Color(.94f, .79f, .52f, .48f);
                line.raycastTarget = false;
            }
            void Toggle(int y, string key, int initial)
            {
                bool on = PlayerPrefs.GetInt(key, initial) != 0;
                void Set(int value)
                {
                    PlayerPrefs.SetInt(key, value);
                    ApplyPreferences();
                    Settings();
                }
                Tab(on ? "✓ 開啟" : "開啟", 324, y, 82, 20, on, () => Set(1));
                Tab(on ? "關閉" : "✓ 關閉", 416, y, 82, 20, !on, () => Set(0));
            }
            Row(65, "總音量", "sound");
            Volume(65, "mumei.master", 1f);
            Row(92, "音樂", "music");
            Volume(92, "mumei.music", .7f);
            Row(119, "音效", "swords");
            Volume(119, "mumei.effects", .8f);
            Row(146, "全部靜音", "mask");
            Toggle(146, "mumei.mute", 0);
            Row(173, "顯示模式", "display");
            Tab("全螢幕", 324, 173, 82, 20, Screen.fullScreen, () => { Screen.fullScreen = true; StartCoroutine(RefreshDisplay()); });
            Tab("視窗", 416, 173, 82, 20, !Screen.fullScreen, () => { Screen.fullScreen = false; StartCoroutine(RefreshDisplay()); });
            Row(200, "垂直同步", "compass");
            Toggle(200, "mumei.vsync", QualitySettings.vSyncCount);
            Row(227, "幀率上限", "dice");
            if (QualitySettings.vSyncCount > 0 && !Application.isMobilePlatform)
                StyleParchmentLabel(Caption("跟隨螢幕更新率", 370, 227, 190));
            else
                foreach (int rate in new[] { 30, 60, 120 })
                    Tab(rate + " FPS", rate == 30 ? 284 : rate == 60 ? 370 : 456, 227, 78, 20,
                        Application.targetFrameRate == rate, () =>
                        {
                            PlayerPrefs.SetInt("mumei.fps", rate);
                            ApplyPreferences();
                            Settings();
                        });
            Row(254, "面板透光", "lantern");
            Volume(254, "mumei.glass", .5f);
            Row(281, "面板動效", "banner");
            Toggle(281, "mumei.motion", 1);
            Row(308, "語言", "book");
            StyleParchmentLabel(Caption("繁體中文", 370, 308, 145));
            QueueRichPage();
        }

        System.Collections.IEnumerator RefreshDisplay()
        {
            yield return null;
            if (_mapRoot.Find("V16_3")) Settings();
        }

        // =========================================================================
        // UNICORN OVERLORD ORNATE 3-STEP NAMELESS PRISONER CHARACTER CREATION
        // =========================================================================
        Button CreationFrame(int step, string title, string subtitle, UnityAction back, string nextLabel, UnityAction next)
        {
            SetDefaultHudVisible(false);
            ClearTemp(_mapRoot);

            PaintedBackdrop("CreateBg", veilOpacity: .32f, artwork: "PrisonDawn");

            var header = CreateImage(_mapRoot, "CreateHeader", new Vector2(0, 296), new Vector2(1210, 96));
            OrnatePanel(header, "parchment");
            if (step == 2) header.sprite = LoadUiSprite("ui_banner_crimson");
            var hTitle = CreateText(header.transform, "Title", 25, TextAnchor.MiddleLeft, new Vector2(-235, 16), new Vector2(610, 36),
                title);
            StyleParchmentLabel(hTitle, true);
            var hSub = CreateText(header.transform, "Sub", 15, TextAnchor.MiddleLeft, new Vector2(-235, -18), new Vector2(640, 28), subtitle);
            StyleParchmentLabel(hSub);

            if (step > 1) CreationIcons(header.transform, step, new Vector2(403, 0));

            var backBtn = CreateButton(_mapRoot, "返回", new Vector2(-505, -312), new Vector2(178, 54), Navigate(back));
            MakeBackIconButton(backBtn);

            if (next == null) return null;
            var nextBtn = CreateButton(_mapRoot, nextLabel, new Vector2(492, -312), new Vector2(228, 56), Navigate(next));
            if (step == 3) StyleParchmentButton(nextBtn, "crimson");
            else MakeStepIcon(nextBtn, true);
            return nextBtn;
        }

        // STEP 1: Independent Head Appearance Swapping inside Gothic Stone & Gold Arch
        void Identity()
        {
            _progress.Portrait = "prisoner_base";
            _progress.Weapon = EquipmentItem.Fist();
            _progress.Helmet = null;
            _progress.Armor = null;
            _progress.Underclothes = null;
            _progress.Shield = null;
            _progress.Boots = null;
            if (string.IsNullOrWhiteSpace(_progress.HeroNameZh))
                _progress.HeroNameZh = PlayerProgress.DefaultName;

            CreationFrame(1, "無銘之徒 · 頭部外貌",
                "赤身無裝、斷鐐逃亡。頭部外貌獨立換件，共用同一副人形 2D 骨骼。",
                ShowTitle, "下一步：入獄身世 →", BackstoryStep);

            BuildIdentityStatusSheet();

            QueueRichPage();
        }

        void BackstoryStep() => ShowBackstoryQuestion(0);

        void ShowBackstoryQuestion(int question)
        {
            int selected = question == 0 ? _progress.Birth : question == 1 ? _progress.Youth : _progress.Motive;
            var next = CreationFrame(2, "入獄前身世問答",
                $"身世抉擇  {question + 1} / 3　·　選好答案後，按右下角箭嘴繼續。",
                () => { if (question == 0) Identity(); else ShowBackstoryQuestion(question - 1); }, "下一步", () =>
                {
                    if (selected < 0) return;
                    if (question == 2) BannerStep();
                    else ShowBackstoryQuestion(question + 1);
                });
            next.name = "BackstoryNext";
            next.interactable = selected >= 0;
            var arrow = next.GetComponent<CanvasGroup>();
            if (!arrow) arrow = next.gameObject.AddComponent<CanvasGroup>();
            arrow.alpha = next.interactable ? 1f : .32f;
            _mapRoot.Find("CreateBgVeil").gameObject.SetActive(false);
            BuildPrisonerPreview(_mapRoot);

            var frame = LoadUiSprite("ui_banner_crimson");

            void QuestionColumn(string header, string intro, string[] options, System.Action<int> pick)
            {
                const float bottomExtension = 40f;
                var col = CreateImage(_mapRoot, "QCol_" + header, new Vector2(300, -14 - bottomExtension / 2), new Vector2(460, 496 + bottomExtension));
                OrnatePanel(col, "parchment");
                var plaque = CreateImage(col.transform, "QuestionBanner", new Vector2(0, 186 + bottomExtension / 2), new Vector2(376, 76));
                plaque.sprite = frame;
                plaque.raycastTarget = false;
                var t = CreateText(col.transform, "H", 20, TextAnchor.MiddleCenter, plaque.rectTransform.anchoredPosition, new Vector2(330, 36), header);
                StyleParchmentLabel(t, true);
                var story = CreateText(col.transform, "StoryIntro", 17, TextAnchor.MiddleCenter,
                    new Vector2(0, 119 + bottomExtension / 2), new Vector2(430, 60), intro);
                story.color = new Color(1f, .94f, .82f);
                story.raycastTarget = false;
                var choices = new Button[options.Length];
                void Mark(int index, bool active)
                {
                    var choice = choices[index];
                    choice.image.overrideSprite = LoadUiSprite(active ? "ui_card_active" : "ui_card_light");
                    foreach (var text in choice.GetComponentsInChildren<Text>())
                        if (text.name == "Label" || text.name == "Effect") text.color = active ? CreamText : Ink;
                    PutPageIcon(choice.transform, "ChoiceIcon", BackstoryIcon(options[index]), new Vector2(-135,0), 56, !active);
                    choice.transform.Find("Selected")?.gameObject.SetActive(active);
                }
                for (int i = 0; i < options.Length; i++)
                {
                    int idx = i;
                    var b = choices[i] = CreateButton(col.transform, options[i], new Vector2(0, 46 + bottomExtension / 2 - i * 82), new Vector2(348, 72), () =>
                    {
                        if (_changingPage) return;
                        if (selected >= 0) Mark(selected, false);
                        selected = idx;
                        pick(idx);
                        Mark(idx, true);
                        next.interactable = true;
                        arrow.alpha = 1f;
                    });
                    OrnateButton(b.image, selected == idx ? "crimson" : "parchment");
                    var txt = b.GetComponentInChildren<Text>();
                    txt.fontSize = 15;
                    StyleParchmentLabel(txt, selected == idx);
                    txt.GetComponent<Outline>().enabled = false;
                }
            }

            if (question == 0)
                QuestionColumn("入獄前身份", "獄卒只記得你的囚號。你低頭看著掌心的繭，\n還記得戴上鐵鐐以前，這雙手靠甚麼謀生？",
                    Q1Options, v => _progress.Birth = v);
            else if (question == 1)
                QuestionColumn("入罪緣由", "那天，書記官讀完判詞，便合上了卷宗。\n沒人問過你，那紙罪狀背後究竟發生了甚麼？",
                    Q2Options, v => _progress.Youth = v);
            else
                QuestionColumn("越獄之夜", "濃煙鑽進牢房，獄卒腰間的鑰匙叮噹作響。\n火光中，他背向你轉過身去。你如何脫身？",
                    Q3Options, v => _progress.Motive = v);
            QueueRichPage();
        }

        // STEP 3: War Banner Color & Emblem Selection (Ornate Gothic Arch + Slate Controls)
        void BannerStep()
        {
            CreationFrame(3, "戰旗顏色與徽章",
                "為這名無銘逃犯選定反旗色調與紋章，將顯示於地圖行軍與戰鬥介面。",
                () => ShowBackstoryQuestion(2), "赤身越獄 · 出發！", ConfirmPrisonerDeparture);

            var preview = CreateImage(_mapRoot, "BannerCard", new Vector2(-325, -14), new Vector2(430, 496));
            OrnatePanel(preview, "parchment");
            var halo = CreateImage(preview.transform, "CrestLight", new Vector2(0, 44), new Vector2(375, 375));
            halo.sprite = LoadSprite("title_sun_glow");
            halo.color = new Color(1f, .75f, .38f, .46f);
            halo.raycastTarget = false;
            var cloth = CreateImage(preview.transform, "Cloth", new Vector2(0, 44), new Vector2(204, 282));
            cloth.sprite = LoadSprite("standard_" + Mathf.Clamp(_progress.FlagShape, 0, 2));
            cloth.color = Dyes[Mathf.Clamp(_progress.FlagColor, 0, Dyes.Length - 1)];
            cloth.preserveAspect = true;
            var sigil = CreateImage(preview.transform, "Sigil", new Vector2(0, 58), new Vector2(114, 114));
            sigil.sprite = LoadSprite("crest_" + Mathf.Clamp(crest, 0, Crests.Length - 1));
            sigil.color = Metals[Mathf.Clamp(_progress.EmblemColor, 0, Metals.Length - 1)];
            sigil.preserveAspect = true;

            var bName = CreateText(preview.transform, "BName", 22, TextAnchor.MiddleCenter, new Vector2(0, -142), new Vector2(360, 36),
                $"「{Crests[Mathf.Clamp(crest, 0, Crests.Length - 1)]}」戰旗");
            StyleParchmentLabel(bName, true);
            var bSum = CreateText(preview.transform, "BSum", 15, TextAnchor.MiddleCenter, new Vector2(0, -184), new Vector2(370, 36),
                $"{_progress.HeroNameZh} · 開局赤身無裝（空手拳擊）");
            StyleParchmentLabel(bSum);

            var panel = CreateImage(_mapRoot, "BannerControls", new Vector2(215, -14), new Vector2(610, 496));
            OrnatePanel(panel, "parchment");

            StyleParchmentLabel(CreateText(panel.transform, "LShape", 18, TextAnchor.MiddleLeft, new Vector2(-190, 178), new Vector2(140, 32), "旗幟形制"), true);
            string[] shapes = { "燕尾旗", "方戰旗", "三角旗" };
            for (int i = 0; i < 3; i++)
            {
                int idx = i;
                var b = CreateButton(panel.transform, shapes[i], new Vector2(-50 + i * 132, 178), new Vector2(122, 46), () =>
                {
                    _progress.FlagShape = idx;
                    BannerStep();
                });
                OrnateButton(b.image, _progress.FlagShape == idx ? "crimson" : "parchment");
                StyleParchmentLabel(b.GetComponentInChildren<Text>(), _progress.FlagShape == idx);
            }

            StyleParchmentLabel(CreateText(panel.transform, "LDye", 18, TextAnchor.MiddleLeft, new Vector2(-190, 108), new Vector2(140, 32), "戰旗底色"), true);
            for (int i = 0; i < Dyes.Length; i++)
            {
                int idx = i;
                var swFrame = CreateImage(panel.transform, "DyeF_" + i, new Vector2(-88 + i * 90, 108), new Vector2(74, 48));
                OrnateButton(swFrame, _progress.FlagColor == idx ? "crimson" : "parchment");
                var sw = CreateButton(swFrame.transform, _progress.FlagColor == idx ? "✓" : "", Vector2.zero, new Vector2(56, 32), () =>
                {
                    _progress.FlagColor = idx;
                    BannerStep();
                });
                sw.image.sprite = null;
                sw.image.color = Dyes[idx];
            }

            StyleParchmentLabel(CreateText(panel.transform, "LCrest", 18, TextAnchor.MiddleLeft, new Vector2(-190, 26), new Vector2(140, 32), "戰旗紋章"), true);
            for (int i = 0; i < Crests.Length; i++)
            {
                int idx = i;
                int row = i / 4, col = i % 4;
                var b = CreateButton(panel.transform, Crests[i], new Vector2(-100 + col * 116, 26 - row * 54), new Vector2(110, 44), () =>
                {
                    crest = idx;
                    _progress.Emblem = idx;
                    BannerStep();
                });
                OrnateButton(b.image, crest == idx ? "crimson" : "parchment");
                var mark = CreateImage(b.transform, "Crest", new Vector2(-36, 0), new Vector2(30, 30));
                mark.sprite = LoadSprite("crest_" + idx);
                mark.preserveAspect = true;
                mark.color = crest == idx ? GoldText : Ink;
                mark.raycastTarget = false;
                var bt = b.GetComponentInChildren<Text>();
                bt.rectTransform.anchoredPosition = new Vector2(16, 0);
                bt.rectTransform.sizeDelta = new Vector2(74, 40);
                bt.fontSize = 14;
                StyleParchmentLabel(bt, crest == idx);
            }

            StyleParchmentLabel(CreateText(panel.transform, "LMetal", 18, TextAnchor.MiddleLeft, new Vector2(-190, -104), new Vector2(140, 32), "紋章金屬"), true);
            string[] metalNames = { "黑鐵", "古金", "銀白" };
            for (int i = 0; i < Metals.Length; i++)
            {
                int idx = i;
                var b = CreateButton(panel.transform, metalNames[i], new Vector2(-50 + i * 132, -104), new Vector2(122, 46), () =>
                {
                    _progress.EmblemColor = idx;
                    BannerStep();
                });
                OrnateButton(b.image, _progress.EmblemColor == idx ? "crimson" : "parchment");
                StyleParchmentLabel(b.GetComponentInChildren<Text>(), _progress.EmblemColor == idx);
            }

            var rndBtn = CreateButton(panel.transform, "隨機戰旗", new Vector2(0, -182), new Vector2(188, 48), () =>
            {
                crest = Random.Range(0, Crests.Length);
                _progress.Emblem = crest;
                _progress.FlagShape = Random.Range(0, 3);
                _progress.FlagColor = Random.Range(0, Dyes.Length);
                _progress.EmblemColor = Random.Range(0, Metals.Length);
                BannerStep();
            });
            QueueRichPage();
            if (!_changingPage && PlayerPrefs.GetInt("mumei.motion", 1) != 0)
                StartCoroutine(GoldSweep(preview.rectTransform));
            OrnateButton(rndBtn.image, "parchment");
            StyleParchmentLabel(rndBtn.GetComponentInChildren<Text>());
        }

        void ConfirmPrisonerDeparture()
        {
            _progress.MaxHp = 30;
            _progress.Gold = 0;
            _progress.Credit = 45;
            _progress.FistBonus = 0;
            _progress.Weapon = EquipmentItem.Fist();
            _progress.SecondWeapon = null;
            _progress.Helmet = null;
            _progress.Armor = null;
            _progress.Underclothes = null;
            _progress.Shield = null;
            _progress.Boots = null;
            _progress.Job = null;
            _progress.Inventory.Clear();
            _progress.Positions.Clear();

            switch (_progress.Birth)
            {
                case 0: _progress.MaxHp += 4; _progress.TraitZh = "鐵匠體魄"; break;
                case 1: _progress.Credit += 10; _progress.AddToPack(EquipmentItem.Bandage()); _progress.TraitZh = "邊境斥候"; break;
                case 2: _progress.Credit += 5; _progress.Equip(EquipmentItem.Trade(true)); _progress.TraitZh = "流亡郎中"; break;
                default: _progress.FistBonus += 1; _progress.Credit -= 10; _progress.TraitZh = "死士鐵拳"; break;
            }
            switch (_progress.Youth)
            {
                case 0: _progress.Gold += 6; _progress.Credit -= 5; break;
                case 1: _progress.MaxHp += 4; _progress.Credit += 5; break;
                case 2: _progress.Credit += 15; _progress.Gold += 2; break;
                default: _progress.MaxHp += 6; _progress.Gold += 4; break;
            }
            switch (_progress.Motive)
            {
                case 0: _progress.FistBonus += 1; break;
                case 1: _progress.Gold += 8; break;
                default: _progress.MaxHp += 4; _progress.Credit += 5; break;
            }

            _progress.Hp = _progress.MaxHp;
            _progress.Credit = Mathf.Clamp(_progress.Credit, 0, 100);
            _progress.ArrangeInventory();
            Depart(Crests[Mathf.Clamp(crest, 0, Crests.Length - 1)]);
        }
    }
}
