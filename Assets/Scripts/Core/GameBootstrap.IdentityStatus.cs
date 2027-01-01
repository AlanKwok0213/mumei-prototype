using UnityEngine;
using UnityEngine.UI;

namespace Mumei
{
    public partial class GameBootstrap
    {
        // =====================================================================
        // Character creation step 1 — status-sheet layout (reference UI/UX).
        // Left: full-body prisoner on a stone floor with a warm glow, no arch.
        // Right: stacked rows (icon + label + value + thin bar + end badge).
        // Only real options are shown: name, shadow mask, hair, beard, skin, scar.
        // =====================================================================
        static readonly Color StatusGold = new Color(0.86f, 0.74f, 0.50f, 1f);
        static readonly Color StatusCream = new Color(0.95f, 0.92f, 0.84f, 1f);
        static readonly Color StatusValue = new Color(0.93f, 0.91f, 0.86f, 1f);

        Image StatusImage(Transform parent, string name, Vector2 pos, Vector2 size, string sprite, Color color)
        {
            var img = CreateImage(parent, name, pos, size);
            if (!string.IsNullOrEmpty(sprite))
            {
                var sp = LoadUiSprite(sprite);
                if (sp != null) img.sprite = sp;
            }
            img.color = color;
            img.raycastTarget = false;
            return img;
        }

        Text StatusText(Transform parent, string name, int size, TextAnchor anchor, Vector2 pos, Vector2 dims, string msg, Color color)
        {
            var t = CreateText(parent, name, size, anchor, pos, dims, msg);
            t.color = color;
            t.raycastTarget = false;
            t.horizontalOverflow = HorizontalWrapMode.Overflow;
            var ol = t.GetComponent<Outline>();
            if (ol != null) { ol.enabled = true; ol.effectColor = new Color(0f, 0f, 0f, 0.85f); ol.effectDistance = new Vector2(1f, -1f); }
            return t;
        }

        Button StatusChevron(Transform parent, string name, Vector2 pos, bool left, UnityEngine.Events.UnityAction onClick)
        {
            var img = CreateImage(parent, name, pos, new Vector2(40f, 48f));
            img.sprite = LoadUiSprite(left ? "ui_status_chev_l" : "ui_status_chev_r");
            img.preserveAspect = true;
            img.color = Color.white;
            var btn = img.gameObject.AddComponent<Button>();
            btn.targetGraphic = img;
            var colors = btn.colors;
            colors.normalColor = Color.white;
            colors.highlightedColor = new Color(1.25f, 1.2f, 1.05f, 1f);
            colors.pressedColor = new Color(0.75f, 0.7f, 0.6f, 1f);
            colors.fadeDuration = 0.08f;
            btn.colors = colors;
            btn.onClick.AddListener(() => { if (effects != null && clickSound != null) effects.PlayOneShot(clickSound); });
            btn.onClick.AddListener(onClick);
            return btn;
        }

        void BuildIdentityStatusSheet()
        {
            var veil = _mapRoot.Find("CreateBgVeil");
            if (veil != null) veil.gameObject.SetActive(false);
            // Step header moves into the right column (reference has no top banner).
            var header = _mapRoot.Find("CreateHeader");
            if (header != null) header.gameObject.SetActive(false);

            var sheet = CreateImage(_mapRoot, "IdentityStatusSheet", Vector2.zero, new Vector2(1280f, 720f));
            sheet.color = new Color(0f, 0f, 0f, 0f);
            sheet.raycastTarget = false;
            var root = sheet.transform;

            var rig = BuildPrisonerPreview(root, out var name, 264);
            BuildAppearanceRows(root, rig, name);
        }

        HumanoidPaperDollRig BuildPrisonerPreview(Transform root, out Text name, float nameY = 205)
        {
            var nameplate = StatusImage(root, "PrisonerNameplate", new Vector2(-318, nameY), new Vector2(338, 54), "ui_row_teal", Color.white);
            nameplate.type = Image.Type.Sliced;
            nameplate.pixelsPerUnitMultiplier = 2.6f;
            foreach (int side in new[] { -1, 1 })
                StatusImage(nameplate.transform, "Finial", new Vector2(side * 140, 0), Vector2.one * 18, "ui_status_diamond", Color.white);
            name = StatusText(nameplate.transform, "Name", 24, TextAnchor.MiddleCenter, Vector2.zero, new Vector2(254, 42), _progress.HeroNameZh, StatusCream);
            name.supportRichText = false;
            var shadow = StatusImage(root, "FootShadow", new Vector2(-318f, -236f), new Vector2(250f, 46f), "ui_contact_shadow", new Color(0f, 0f, 0f, 0.75f));
            var rig = HumanoidPaperDollRig.Create(root, "PrisonerPreviewRig", new Vector2(-318f, -232f), 1.22f);
            rig.IsCombatStance = false;
            rig.StaticPreview = true;
            rig.ApplyPlayer(_progress);
            rig.PlayAnim(RigAnimState.Idle);
            UpdateAppearance(rig);
            var capPlate = StatusImage(root, "PreviewCapPlate", new Vector2(-318f, -268f), new Vector2(440f, 34f), "ui_row_teal", Color.white);
            capPlate.type = Image.Type.Sliced;
            capPlate.pixelsPerUnitMultiplier = 3.2f;
            StatusText(root, "PreviewCap", 15, TextAnchor.MiddleCenter, new Vector2(-318f, -268f), new Vector2(430f, 26f),
                "初始狀態：赤身粗布纏腰 · 斷裂鐵鐐 · 空手拳擊", new Color(0.90f, 0.82f, 0.64f, 1f));
            return rig;
        }

        void UpdateAppearance(HumanoidPaperDollRig rig)
        {
            int skin = Mathf.Clamp(_progress.Skin, 0, 3);
            rig.SetPaintedCombat("paint_creation_skin_" + skin);
            int hair = Mathf.Clamp(_progress.Hair, 0, 3);
            int beard = Mathf.Clamp(_progress.Beard, 0, 3);
            int scar = Mathf.Clamp(_progress.Scar, 0, 3);
            if (_progress.ShadowMask)
                rig.SetPaintedOverlays(new[] { "feat_shadow_mask" });
            else
                rig.SetPaintedOverlays(new[] { "feat_hair_" + hair, "feat_beard_" + beard, "feat_scar_" + scar });

        }

        System.Collections.IEnumerator GoldSweep(RectTransform track)
        {
            var glint = StatusImage(track, "GoldSweep", Vector2.zero, new Vector2(16, 16),
                "ui_status_diamond", Color.white);
            glint.raycastTarget = false;
            for (float t = 0; glint && t < 1; t += Time.unscaledDeltaTime / .32f)
            {
                glint.rectTransform.anchoredPosition = new Vector2(Mathf.SmoothStep(-.48f, .48f, t) * track.rect.width, 0);
                glint.color = new Color(1f, .92f, .62f, Mathf.Sin(t * Mathf.PI));
                yield return null;
            }
            if (glint) Destroy(glint.gameObject);
        }

        void BuildAppearanceRows(Transform root, HumanoidPaperDollRig rig, Text name)
        {
            Text detail = null;
            Image active = null;
            void FocusRow(Transform row, string message)
            {
                if (active) active.color = new Color(1f, 1f, 1f, .96f);
                active = row.GetComponent<Image>();
                active.color = new Color(.65f, 1f, .94f);
                detail.text = message;
            }

            void RefreshRow(Transform row, string value, string badge, float fraction)
            {
                UpdateAppearance(rig);
                var label = row.Find("Value").GetComponent<Text>();
                label.text = value;
                row.Find("Badge/BadgeText").GetComponent<Text>().text = badge;
                var track = row.Find("BarTrack").GetComponent<RectTransform>();
                row.Find("BarFill").GetComponent<RectTransform>().sizeDelta = new Vector2(track.rect.width * fraction, 5);
                if (PlayerPrefs.GetInt("mumei.motion", 1) == 0) return;
                label.canvasRenderer.SetColor(new Color(1f, .72f, .32f));
                label.CrossFadeColor(Color.white, .32f, true, false);
                StartCoroutine(GoldSweep(track));
            }
            const float rowL = 70f;     // row plate left edge
            const float rowR = 556f;    // row plate right edge (badge overlaps)
            const float rowH = 54f;
            const float pitch = 62f;
            float rowW = rowR - rowL;
            float rowCx = (rowL + rowR) * 0.5f;

            var backPanel = StatusImage(root, "StatusBackPanel", new Vector2(rowCx + 16f, 36f), new Vector2(640f, 612f), "ui_panel_jewel", new Color(1f, 1f, 1f, 0.94f));
            backPanel.type = Image.Type.Sliced;
            backPanel.pixelsPerUnitMultiplier = 1.6f;
            backPanel.transform.SetAsFirstSibling();

            // Header lines (real step info, laid out like the reference's two header lines + gem line)
            var titleBanner = CreateImage(root, "AppearanceBanner", new Vector2(rowL + 130, 260), new Vector2(308, 68));
            titleBanner.sprite = LoadUiSprite("ui_banner_crimson");
            titleBanner.raycastTarget = false;
            StatusText(root, "Appearance", 26, TextAnchor.MiddleCenter, new Vector2(rowL + 130, 260), new Vector2(240, 44), "監犯外貌", Color.white);
            CreationIcons(root, 1, new Vector2(rowCx + 130, 260));
            StatusImage(root, "HeaderRule", new Vector2(rowCx + 11, 208), new Vector2(528, 2), "ui_status_white", StatusGold);
            StatusImage(root, "HeaderGem", new Vector2(rowCx + 11, 208), Vector2.one * 16, "ui_status_diamond", Color.white);

            float y0 = 160f;

            // Build one row plate + icon + label + diamond + bar + badge. Returns the row transform.
            Transform Row(int index, string key, string icon, string label, float fill, Color barColor, string badge)
            {
                float y = y0 - index * pitch;
                var plate = CreateImage(root, "StatusRow_" + key, new Vector2(rowCx, y), new Vector2(rowW, rowH));
                plate.sprite = LoadUiSprite("ui_row_teal");
                plate.type = Image.Type.Sliced;
                plate.pixelsPerUnitMultiplier = 2.6f;
                plate.color = new Color(1f, 1f, 1f, 0.96f);
                plate.raycastTarget = false;
                var pr = plate.transform;


                var ic = StatusImage(pr, "Icon", new Vector2(-rowW * 0.5f + 26f, 3f), new Vector2(34f, 34f), icon, Color.white);
                ic.preserveAspect = true;

                StatusText(pr, "Label", 21, TextAnchor.MiddleLeft, new Vector2(-rowW * 0.5f + 150f, 4f), new Vector2(200f, 32f), label, StatusGold);
                StatusImage(pr, "Diamond", new Vector2(-rowW * 0.5f + 262f, 4f), new Vector2(12f, 12f), "ui_status_diamond", Color.white);

                // thin bar along the bottom: dark track + colored fill
                float barL = -rowW * 0.5f + 22f;
                float barR = rowW * 0.5f - 6f;
                float barW = barR - barL;
                var track = StatusImage(pr, "BarTrack", new Vector2((barL + barR) * 0.5f, -rowH * 0.5f + 5f), new Vector2(barW, 5f), "ui_status_white", new Color(0.16f, 0.13f, 0.10f, 0.95f));
                var fillImg = StatusImage(pr, "BarFill", new Vector2(barL, -rowH * 0.5f + 5f), new Vector2(barW * Mathf.Clamp01(fill), 5f), "ui_status_white", barColor);
                fillImg.rectTransform.pivot = new Vector2(0f, 0.5f);
                fillImg.rectTransform.anchoredPosition = new Vector2(barL, -rowH * 0.5f + 5f);
                // bright leading edge of the fill
                StatusImage(pr, "BarLine", new Vector2((barL + barR) * 0.5f, -rowH * 0.5f + 1.5f), new Vector2(barW, 1.2f), "ui_status_white", new Color(0.62f, 0.52f, 0.34f, 0.55f));

                // end badge
                var bd = StatusImage(pr, "Badge", new Vector2(rowW * 0.5f + 30f, 0f), new Vector2(76f, 58f), "ui_status_badge", Color.white);
                bd.preserveAspect = true;
                if (!string.IsNullOrEmpty(badge))
                    StatusText(bd.transform, "BadgeText", 26, TextAnchor.MiddleCenter, new Vector2(2f, 0f), new Vector2(60f, 40f), badge, StatusCream);
                return pr;
            }

            Color brass = new Color(0.78f, 0.64f, 0.38f, 1f);
            Color brassLight = new Color(0.86f, 0.74f, 0.48f, 1f);
            Color oxblood = new Color(0.58f, 0.30f, 0.24f, 1f);
            Color bronze = new Color(0.66f, 0.52f, 0.32f, 1f);

            // Row 0: name
            {
                var pr = Row(0, "name", "ui_pageico_quill", "輸入名稱", 1f, brass, "");
                var box = CreateImage(pr, "NameBox", new Vector2(-rowW * 0.5f + 372f, 4f), new Vector2(190f, 40f));
                box.sprite = LoadUiSprite("ui_status_white");
                box.color = new Color(.03f, .05f, .08f, .8f);
                var field = box.gameObject.AddComponent<InputField>();
                field.targetGraphic = box;
                field.caretColor = GoldText;
                var nameText = CreateText(box.transform, "Val", 24, TextAnchor.MiddleCenter, Vector2.zero, new Vector2(186f, 36f), "");
                nameText.color = StatusValue;
                nameText.supportRichText = false;
                var ol = nameText.GetComponent<Outline>();
                if (ol != null) { ol.enabled = true; ol.effectColor = new Color(0f, 0f, 0f, 0.85f); }
                field.textComponent = nameText;
                field.text = _progress.HeroNameZh;
                field.characterLimit = 8;
                field.onValueChanged.AddListener(v =>
                {
                    name.text = string.IsNullOrWhiteSpace(v) ? PlayerProgress.DefaultName : v.Trim();
                    FocusRow(pr, "名號　·　最多八個字，留空則沿用「無銘」。");
                });
                field.onEndEdit.AddListener(v =>
                {
                    _progress.HeroNameZh = string.IsNullOrWhiteSpace(v) ? PlayerProgress.DefaultName : v.Trim();
                    field.SetTextWithoutNotify(_progress.HeroNameZh);
                });
                StatusText(pr, "EditHint", 13, TextAnchor.MiddleCenter, new Vector2(-rowW * 0.5f + 372f, -14f), new Vector2(190f, 18f), "", StatusGold);
            }

            // Row 1: shadow mask toggle
            {
                var pr = Row(1, "mask", "ui_pageico_mask", "暗影白瞳", _progress.ShadowMask ? 1f : 0f, oxblood, _progress.ShadowMask ? "開" : "關");
                var val = StatusText(pr, "Value", 23, TextAnchor.MiddleCenter, new Vector2(-rowW * 0.5f + 372f, 4f), new Vector2(220f, 34f),
                    _progress.ShadowMask ? "開啟（黑面白瞳）" : "關閉（顯示面容）", StatusValue);
                var hit = CreateImage(pr, "MaskToggle", new Vector2(0f, 0f), new Vector2(rowW + 60f, rowH));
                hit.sprite = LoadUiSprite("ui_status_white");
                hit.color = new Color(1f, 1f, 1f, 0.001f);
                var btn = hit.gameObject.AddComponent<Button>();
                btn.targetGraphic = hit;
                btn.onClick.AddListener(() => { if (effects != null && clickSound != null) effects.PlayOneShot(clickSound); });
                btn.onClick.AddListener(() =>
                {
                    bool enabledMask = _progress.ShadowMask = !_progress.ShadowMask;
                    FocusRow(pr, enabledMask ? "暗影白瞳　·　面具遮住面容，取下後會恢復原有外貌。" : "面容已顯露　·　可預覽髮型、鬍鬚及傷疤。");
                    RefreshRow(pr, enabledMask ? "開啟（黑面白瞳）" : "關閉（顯示面容）",
                        enabledMask ? "開" : "關", enabledMask ? 1f : 0f);
                });
            }

            void CycleRow(int index, string key, string icon, string label, string[] options, int current, System.Action<int> set, Color bar)
            {
                int cur = Mathf.Clamp(current, 0, options.Length - 1);
                var pr = Row(index, key, icon, label, (cur + 1f) / options.Length, bar, (cur + 1).ToString());
                void Change(int direction)
                {
                    cur = (cur + direction + options.Length) % options.Length;
                    set(cur);
                    FocusRow(pr, _progress.ShadowMask && key != "skin"
                        ? $"{label}　·　{options[cur]}　｜　關閉暗影白瞳即可預覽。"
                        : $"{label}　·　{options[cur]}　｜　{cur + 1} / {options.Length}");
                    RefreshRow(pr, options[cur], (cur + 1).ToString(), (cur + 1f) / options.Length);
                }
                StatusChevron(pr, "Prev_" + key, new Vector2(-rowW * 0.5f + 292f, 4f), true, () => Change(-1));
                StatusText(pr, "Value", 23, TextAnchor.MiddleCenter, new Vector2(-rowW * 0.5f + 372f, 4f), new Vector2(130f, 34f), options[cur], StatusValue);
                StatusChevron(pr, "Next_" + key, new Vector2(-rowW * 0.5f + 452f, 4f), false, () => Change(1));
            }

            CycleRow(2, "hair", "ui_pageico_comb", "髮型樣式", HairNames, _progress.Hair, v => { _progress.Hair = v; }, brassLight);
            CycleRow(3, "beard", "ui_pageico_razor", "鬍鬚樣式", BeardNames, _progress.Beard, v => { _progress.Beard = v; }, brass);
            CycleRow(4, "skin", "ui_pageico_profile", "膚色基調", SkinNames, _progress.Skin, v => { _progress.Skin = v; }, bronze);
            CycleRow(5, "scar", "ui_pageico_bandage", "面部傷疤", ScarNames, _progress.Scar, v => { _progress.Scar = v; }, oxblood);

            float noteY = y0 - 6 * pitch + 4f;
            var strip = StatusImage(root, "Details", new Vector2(rowCx + 10, noteY), new Vector2(542, 52), "ui_card_panel", Color.white);
            strip.type = Image.Type.Sliced;
            StatusImage(strip.transform, "DetailGem", new Vector2(-246, 0), Vector2.one * 16, "ui_status_diamond", Color.white);
            detail = StatusText(strip.transform, "StatusNote", 17, TextAnchor.MiddleLeft, new Vector2(12, 0), new Vector2(480, 44),
                "點選名號輸入名字，或用左右箭嘴調整外貌。", StatusCream);
        }

        // Runs after the shared enrichment so this page keeps the reference look.
        void FinishIdentityStatusSheet()
        {
            if (_mapRoot == null) return;
            var sheet = _mapRoot.Find("IdentityStatusSheet");
            if (sheet == null) return;
            var header = _mapRoot.Find("CreateHeader");
            if (header != null) header.gameObject.SetActive(false);
            var veil = _mapRoot.Find("CreateBgVeil");
            if (veil != null) veil.gameObject.SetActive(false);

            foreach (Transform child in _mapRoot)
            {
                if (child.name.StartsWith("RichBanner_")) child.gameObject.SetActive(false);
            }
        }
    }
}
