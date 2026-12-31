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
        Image ParchmentScene(string heading, Vector2 panelSize)
        {
            ClearTemp(_mapRoot);
            var bg = CreateImage(_mapRoot, "ParchBg", Vector2.zero, new Vector2(1280, 720));
            bg.sprite = LoadSprite("ui_dialog_bg") ?? LoadSprite("title_bg_plate");
            bg.color = Color.white;
            var veil = CreateImage(_mapRoot, "ParchVeil", Vector2.zero, new Vector2(1280, 720));
            veil.color = new Color(.14f, .10f, .07f, .38f);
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
            var page = CreateImage(_mapRoot, "V16_" + number, Vector2.zero, new Vector2(1280, 720));
            page.sprite = LoadSprite("v16_" + number);
            var backBtn = CreateButton(_mapRoot, "返回", AtPage(67, 328), new Vector2(164, 60), back);
            StyleParchmentButton(backBtn, "parchment");
            if (next != null)
            {
                var nextBtn = CreateButton(_mapRoot, number == 6 ? "出發" : "下一步", AtPage(573, 330), new Vector2(164, 60), next);
                StyleParchmentButton(nextBtn, "crimson");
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

        void Settings()
        {
            Page(3, () => { PlayerPrefs.Save(); ShowTitle(); });
            var settingsTitle = Caption("設定", 320, 28, 160, false);
            StyleParchmentLabel(settingsTitle, true);
            settingsTitle.fontSize = 28;
            void Volume(int y, string key, float initial)
            {
                var track = CreateImage(_mapRoot, key, AtPage(360, y), new Vector2(340, 32));
                track.color = Color.clear;
                var bar = CreateImage(track.transform, "Track", Vector2.zero, new Vector2(340, 6));
                bar.color = new Color(.62f, .45f, .22f);
                var knob = CreateImage(track.transform, "Handle", Vector2.zero, new Vector2(28, 28));
                var knobSp = LoadUiSprite("ui_slider_knob");
                if (knobSp != null) { knob.sprite = knobSp; knob.preserveAspect = true; knob.color = Color.white; }
                else knob.color = new Color(.78f, .58f, .22f);
                var slider = track.gameObject.AddComponent<Slider>();
                slider.handleRect = knob.rectTransform;
                slider.targetGraphic = knob;
                slider.value = PlayerPrefs.GetFloat(key, initial);
                var value = Caption(Mathf.RoundToInt(slider.value * 100).ToString(), 470, y, 34);
                slider.onValueChanged.AddListener(v =>
                {
                    value.text = Mathf.RoundToInt(v * 100).ToString();
                    PlayerPrefs.SetFloat(key, v);
                    if (key == "mumei.effects") effects.volume = v;
                    else music.volume = v;
                });
            }
            Volume(81, "mumei.music", .7f);
            Volume(131, "mumei.effects", .8f);
            var musicLbl = Caption("音樂", 168, 81, 70);
            StyleParchmentLabel(musicLbl, true);
            var sfxLbl = Caption("音效", 168, 131, 70);
            StyleParchmentLabel(sfxLbl, true);
            var displayLbl = Caption("畫面", 168, 181, 70);
            StyleParchmentLabel(displayLbl, true);
            Tab("全螢幕", 296, 181, 84, 24, Screen.fullScreen, () => { Screen.fullScreen = true; StartCoroutine(RefreshDisplay()); });
            Tab("視窗", 393, 181, 84, 24, !Screen.fullScreen, () => { Screen.fullScreen = false; StartCoroutine(RefreshDisplay()); });
            var langLbl = Caption("語言", 168, 236, 70);
            StyleParchmentLabel(langLbl, true);
            var langVal = Caption("繁體中文", 340, 236, 145);
            StyleParchmentLabel(langVal);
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
        void CreationFrame(int step, string title, string subtitle, UnityAction back, string nextLabel, UnityAction next)
        {
            SetDefaultHudVisible(false);
            ClearTemp(_mapRoot);

            // Warm painted title landscape (Unicorn Overlord parchment UI)
            var bg = CreateImage(_mapRoot, "CreateBg", Vector2.zero, new Vector2(1280, 720));
            bg.sprite = LoadSprite("ui_dialog_bg") ?? LoadSprite("stage_1");
            bg.color = Color.white;
            var veil = CreateImage(_mapRoot, "CreateVeil", Vector2.zero, new Vector2(1280, 720));
            veil.color = new Color(.18f, .12f, .08f, .28f);

            var header = CreateImage(_mapRoot, "CreateHeader", new Vector2(0, 296), new Vector2(1210, 96));
            OrnatePanel(header, "parchment");
            var hTitle = CreateText(header.transform, "Title", 25, TextAnchor.MiddleLeft, new Vector2(-235, 16), new Vector2(610, 36),
                $"第 {step}/3 步　·　{title}");
            StyleParchmentLabel(hTitle, true);
            var hSub = CreateText(header.transform, "Sub", 15, TextAnchor.MiddleLeft, new Vector2(-235, -18), new Vector2(640, 28), subtitle);
            StyleParchmentLabel(hSub);

            string[] stepNames = { "① 監犯外貌", "② 入獄身世", "③ 戰旗徽章" };
            for (int i = 0; i < 3; i++)
            {
                var pip = CreateImage(header.transform, "Pip" + i, new Vector2(215 + i * 150, 0), new Vector2(142, 46));
                OrnateButton(pip, i + 1 == step ? "crimson" : "parchment");
                var pt = CreateText(pip.transform, "T", 15, TextAnchor.MiddleCenter, Vector2.zero, new Vector2(130, 34), stepNames[i]);
                StyleParchmentLabel(pt, i + 1 == step);
            }

            var backBtn = CreateButton(_mapRoot, "返回", new Vector2(-505, -312), new Vector2(178, 54), back);
            StyleParchmentButton(backBtn, "parchment");

            var nextBtn = CreateButton(_mapRoot, nextLabel, new Vector2(492, -312), new Vector2(228, 56), next);
            StyleParchmentButton(nextBtn, "crimson");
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
            if (string.IsNullOrEmpty(_progress.HeroNameZh) || _progress.HeroNameZh == "無銘武士")
                _progress.HeroNameZh = "無銘監犯";

            CreationFrame(1, "無銘監犯 · 頭部外貌",
                "赤身無裝、斷鐐逃亡。頭部外貌獨立換件，共用同一副人形 2D 骨骼。",
                () => Slots(true), "下一步：入獄身世 →", BackstoryStep);

            // Left: Medieval Gothic Stone & Gold Arch Portrait Frame + soft contact shadow (no board-game ring!)
            var arch = CreateImage(_mapRoot, "GothicArch", new Vector2(-330, -14), new Vector2(420, 505));
            var archSp = LoadUiSprite("ui_gothic_arch");
            if (archSp != null) { arch.sprite = archSp; arch.preserveAspect = true; arch.color = Color.white; }
            else OrnatePanel(arch, "parchment");

            var shadow = CreateImage(arch.transform, "FootShadow", new Vector2(0, -162), new Vector2(195, 42));
            shadow.sprite = LoadUiSprite("ui_contact_shadow");
            shadow.raycastTarget = false;

            var rig = HumanoidPaperDollRig.Create(arch.transform, "PrisonerPreviewRig", new Vector2(0, -164), 1.04f);
            rig.IsCombatStance = false; // Relaxed upright inspection stance in creation!
            rig.ApplyPlayer(_progress);
            rig.PlayAnim(RigAnimState.Idle);
            int skin = Mathf.Clamp(_progress.Skin, 0, 3);
            rig.SetPaintedCombat("paint_creation_skin_" + skin);
            int hair = Mathf.Clamp(_progress.Hair, 0, 3);
            int beard = Mathf.Clamp(_progress.Beard, 0, 3);
            int scar = Mathf.Clamp(_progress.Scar, 0, 3);
            if (_progress.ShadowMask)
            {
                // Optional classic black-face / white-eye mask; default is off so face stays visible.
                rig.SetPaintedOverlays(new[] { "feat_shadow_mask" });
            }
            else
            {
                rig.SetPaintedOverlays(new[] {
                    "feat_hair_" + hair,
                    "feat_beard_" + beard,
                    "feat_scar_" + scar
                });
            }

            var caption = CreateText(arch.transform, "PreviewCap", 14, TextAnchor.MiddleCenter, new Vector2(0, -214), new Vector2(360, 28),
                "初始狀態：赤身粗布纏腰 · 斷裂鐵鐐 · 空手拳擊");
            StyleParchmentLabel(caption);

            // Right: Ornate Dark-Slate Filigree Form Panel
            var form = CreateImage(_mapRoot, "FormCard", new Vector2(215, -14), new Vector2(610, 500));
            OrnatePanel(form, "parchment");

            StyleParchmentLabel(CreateText(form.transform, "NameLbl", 18, TextAnchor.MiddleLeft, new Vector2(-180, 178), new Vector2(160, 34), "囚犯名號"), true);
            var nameBox = CreateImage(form.transform, "NameBox", new Vector2(62, 178), new Vector2(340, 52));
            OrnateButton(nameBox, "parchment");
            var nameField = nameBox.gameObject.AddComponent<InputField>();
            var nameText = CreateText(nameBox.transform, "Val", 20, TextAnchor.MiddleCenter, Vector2.zero, new Vector2(300, 38), "");
            StyleParchmentLabel(nameText, true);
            nameField.textComponent = nameText;
            nameField.text = _progress.HeroNameZh;
            nameField.onEndEdit.AddListener(v => { if (!string.IsNullOrWhiteSpace(v)) _progress.HeroNameZh = v.Trim(); });

            StyleParchmentLabel(CreateText(form.transform, "MaskLbl", 18, TextAnchor.MiddleLeft, new Vector2(-180, 114), new Vector2(160, 34), "暗影白瞳"), true);
            var maskBtn = CreateButton(form.transform, _progress.ShadowMask ? "開啟（黑面白瞳）" : "關閉（顯示面容）",
                new Vector2(62, 114), new Vector2(340, 48), () =>
                {
                    _progress.ShadowMask = !_progress.ShadowMask;
                    Identity();
                });
            StyleParchmentButton(maskBtn, _progress.ShadowMask ? "crimson" : "parchment");

            void CycleRow(string label, float y, string[] options, int current, System.Action<int> set)
            {
                StyleParchmentLabel(CreateText(form.transform, "L_" + label, 18, TextAnchor.MiddleLeft, new Vector2(-180, y), new Vector2(160, 34), label), true);

                // Forged Wrought-Iron Left Arrow Button
                var bL = CreateButton(form.transform, "", new Vector2(-68, y), new Vector2(56, 44), () =>
                {
                    set((current + options.Length - 1) % options.Length);
                    Identity();
                });
                var spL = LoadUiSprite("ui_ico_arrow_l");
                if (spL != null) { bL.image.sprite = spL; bL.image.preserveAspect = true; bL.image.color = Color.white; }
                else OrnateButton(bL.image, "parchment");

                var valBg = CreateImage(form.transform, "V_" + label, new Vector2(62, y), new Vector2(182, 46));
                OrnateButton(valBg, "parchment");
                StyleParchmentLabel(CreateText(valBg.transform, "T", 18, TextAnchor.MiddleCenter, Vector2.zero, new Vector2(160, 34),
                    options[Mathf.Clamp(current, 0, options.Length - 1)]));

                // Forged Wrought-Iron Right Arrow Button
                var bR = CreateButton(form.transform, "", new Vector2(192, y), new Vector2(56, 44), () =>
                {
                    set((current + 1) % options.Length);
                    Identity();
                });
                var spR = LoadUiSprite("ui_ico_arrow_r");
                if (spR != null) { bR.image.sprite = spR; bR.image.preserveAspect = true; bR.image.color = Color.white; }
                else OrnateButton(bR.image, "parchment");
            }

            CycleRow("髮型樣式", 48, HairNames, _progress.Hair, v => { _progress.Hair = v; });
            CycleRow("鬍鬚樣式", -14, BeardNames, _progress.Beard, v => { _progress.Beard = v; });
            CycleRow("膚色基調", -76, SkinNames, _progress.Skin, v => _progress.Skin = v);
            CycleRow("面部傷疤", -138, ScarNames, _progress.Scar, v => { _progress.Scar = v; });

            var note = CreateText(form.transform, "Note", 14, TextAnchor.MiddleCenter, new Vector2(0, -198), new Vector2(520, 42),
                "提示：預設顯示面容；「暗影白瞳」可選開啟。髮型／鬍鬚／傷疤疊喺可見面容之上。");
            QueueRichPage();
            StyleParchmentLabel(note);
        }

        // STEP 2: Mount & Blade-Style Pre-Prison Backstory Q&A (Ornate Slate + Parchment/Crimson Cards)
        void BackstoryStep()
        {
            CreationFrame(2, "入獄前身世問答",
                "回答三道身世抉擇，決定逃犯初始數值、信用與特質（開局一律赤身無裝、空手起步）。",
                Identity, "下一步：選擇戰旗 →", BannerStep);

            void QuestionColumn(string header, float x, string[] options, int selected, System.Action<int> pick)
            {
                var col = CreateImage(_mapRoot, "QCol_" + header, new Vector2(x, -14), new Vector2(388, 496));
                OrnatePanel(col, "parchment");
                var t = CreateText(col.transform, "H", 20, TextAnchor.MiddleCenter, new Vector2(0, 186), new Vector2(330, 36), header);
                StyleParchmentLabel(t, true);
                for (int i = 0; i < options.Length; i++)
                {
                    int idx = i;
                    var b = CreateButton(col.transform, options[i], new Vector2(0, 108 - i * 92), new Vector2(326, 76), () =>
                    {
                        pick(idx);
                        BackstoryStep();
                    });
                    OrnateButton(b.image, selected == idx ? "crimson" : "parchment");
                    var txt = b.GetComponentInChildren<Text>();
                    txt.fontSize = 15;
                    StyleParchmentLabel(txt, selected == idx);
                    txt.GetComponent<Outline>().enabled = false;
                }
            }

            QuestionColumn("一 · 入獄前身份", -404, Q1Options, _progress.Birth, v => _progress.Birth = v);
            QuestionColumn("二 · 入罪緣由", 0, Q2Options, _progress.Youth, v => _progress.Youth = v);
            QueueRichPage();
            QuestionColumn("三 · 越獄之夜", 404, Q3Options, _progress.Motive, v => _progress.Motive = v);
        }

        // STEP 3: War Banner Color & Emblem Selection (Ornate Gothic Arch + Slate Controls)
        void BannerStep()
        {
            CreationFrame(3, "戰旗顏色與徽章",
                "為這名無銘逃犯選定反旗色調與紋章，將顯示於地圖行軍與戰鬥介面。",
                BackstoryStep, "赤身越獄 · 出發！", ConfirmPrisonerDeparture);

            var preview = CreateImage(_mapRoot, "BannerCard", new Vector2(-325, -14), new Vector2(430, 496));
            OrnatePanel(preview, "parchment");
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
                var bt = b.GetComponentInChildren<Text>();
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
