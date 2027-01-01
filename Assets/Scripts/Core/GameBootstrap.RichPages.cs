using System.Collections;
using UnityEngine;
using UnityEngine.UI;

namespace Mumei
{
    public partial class GameBootstrap
    {
        bool _richQueued;

        void ResetRichMotion()
        {
            if (_mapRoot == null) return;
            if (_mapRoot.Find("V16_2") != null)
            {
                var back = _mapRoot.Find("Btn_返回") as RectTransform;
                if (back != null) MakeBackIconButton(back.GetComponent<Button>());
            }

            var entrance = _mapRoot.GetComponent<UiEntranceFx>();
            if (entrance != null) entrance.Finish();
            _mapRoot.localScale = Vector3.one;
            var group = _mapRoot.GetComponent<CanvasGroup>();
            if (group != null) group.alpha = 1f;
        }

        void QueueRichPage()
        {
            if (_mapRoot == null) return;
            var existing = _mapRoot.Find("RichPageMark");
            if (existing != null) DestroyImmediate(existing.gameObject);
            var mark = new GameObject("RichPageMark", typeof(RectTransform));
            mark.transform.SetParent(_mapRoot, false);
            var marker = mark.GetComponent<RichPageMarker>();
            if (marker == null) marker = mark.AddComponent<RichPageMarker>();
            marker.Enrich = () =>
            {
                Debug.Log("RICH_PAGE_ENRICH");
                EnrichRichPage();
            };
            marker.enabled = true;
            EnrichRichPage();
            if (_changingPage && PlayerPrefs.GetInt("mumei.motion", 1) != 0)
            {
                var entrance = _mapRoot.GetComponent<UiEntranceFx>();
                if (entrance == null) _mapRoot.gameObject.AddComponent<UiEntranceFx>();
                else entrance.Replay();
            }
        }

        static bool SpriteIs(Image image, string name)
        {
            return image != null && image.sprite != null && image.sprite.name == name;
        }

        static float PanelOpacity() => Mathf.Lerp(.94f, .36f, PlayerPrefs.GetFloat("mumei.glass", .5f));

        void EnrichRichPage()
        {
            var jewel = LoadUiSprite("ui_panel_jewel");
            var jewelWine = LoadUiSprite("ui_panel_jewel_wine");
            var rowTeal = LoadUiSprite("ui_row_teal");
            var ruby = LoadUiSprite("ui_btn_ruby");
            var sapphire = LoadUiSprite("ui_btn_sapphire");
            var gold = LoadUiSprite("ui_btn_gold");
            var glowSprite = LoadUiSprite("ui_btn_glow");
            var crimsonBanner = LoadUiSprite("ui_banner_crimson");
            var azureBanner = LoadUiSprite("ui_banner_azure");
            var cream = new Color(1f, 0.98f, 0.93f);
            var inkOnGold = new Color(0.26f, 0.14f, 0.07f);

            // Both panel variants share the restrained translucent charcoal palette.
            bool preferWine = _mapRoot.Find("ParchPanel") != null
                || _mapRoot.Find("Panel") != null
                || _mapRoot.Find("ShopPanel") != null;

            int panelIndex = 0;
            foreach (var img in _mapRoot.GetComponentsInChildren<Image>(true))
            {
                if (img.sprite == null) continue;
                string n = img.sprite.name;
                if (n == "ui_panel_parchment" || n == "ui_panel_slate" || n == "ui_panel_jewel" || n == "ui_panel_jewel_wine")
                {
                    bool wine = preferWine || (panelIndex % 2 == 1);
                    var pick = wine && jewelWine != null ? jewelWine : jewel;
                    if (pick != null)
                    {
                        img.sprite = pick;
                        img.color = Color.white;
                        img.type = Image.Type.Simple;
                    }
                    panelIndex++;
                }
                else if (n == "ui_btn_crimson")
                {
                    if (ruby != null) { img.sprite = ruby; img.color = Color.white; img.type = Image.Type.Simple; }
                }
                else if (n == "ui_btn_iron")
                {
                    if (sapphire != null) { img.sprite = sapphire; img.color = Color.white; img.type = Image.Type.Simple; }
                }
                else if (n == "ui_btn_parchment" || n == "ui_brass" || n == "ui_vellum" || n == "ui_btn_gold")
                {
                    // Empty save slots use translucent charcoal rows.
                    bool emptySlot = false;
                    var btn = img.GetComponent<Button>();
                    var label = btn != null ? btn.GetComponentInChildren<Text>() : null;
                    if (label != null && label.text.Contains("空白") && rowTeal != null)
                    {
                        img.sprite = rowTeal;
                        emptySlot = true;
                    }
                    else if (gold != null)
                    {
                        img.sprite = gold;
                    }
                    if (!emptySlot && gold != null && img.sprite == gold)
                    {
                        img.color = Color.white;
                        img.type = Image.Type.Simple;
                    }
                    else if (emptySlot)
                    {
                        img.color = Color.white;
                        img.type = Image.Type.Simple;
                    }
                }
                else if (n == "ui_leather_cell")
                {
                    // Warm charcoal inventory cells, slightly translucent.
                    img.color = new Color(0.40f, 0.37f, 0.32f, 0.82f);
                }
            }

            // Readable cream text on dark jewel surfaces; keep dark ink only on gold plates.
            foreach (var label in _mapRoot.GetComponentsInChildren<Text>(true))
            {
                if (label == null) continue;
                var parentImg = label.transform.parent != null ? label.transform.parent.GetComponent<Image>() : null;
                string pn = parentImg != null && parentImg.sprite != null ? parentImg.sprite.name : "";
                bool onGold = pn == "ui_btn_gold" || pn == "ui_btn_parchment";
                bool onJewelBtn = pn == "ui_btn_ruby" || pn == "ui_btn_sapphire" || pn == "ui_row_teal"
                    || pn == "ui_banner_crimson" || pn == "ui_banner_azure";
                bool darkInk = label.color.r < 0.45f && label.color.g < 0.35f && label.color.b < 0.30f;
                if (onGold)
                {
                    label.color = inkOnGold;
                    var ol = label.GetComponent<Outline>();
                    if (ol != null) ol.enabled = false;
                }
                else if (onJewelBtn || darkInk)
                {
                    label.color = cream;
                    var ol = label.GetComponent<Outline>();
                    if (ol != null)
                    {
                        ol.enabled = true;
                        ol.effectColor = new Color(0.02f, 0.02f, 0.02f, 0.9f);
                        ol.effectDistance = new Vector2(1.2f, -1.2f);
                    }
                }
            }

            foreach (var btn in _mapRoot.GetComponentsInChildren<Button>(true))
            {
                var img = btn.image;
                if (img == null || img.sprite == null) continue;
                string n = img.sprite.name;
                bool rubyBtn = n == "ui_btn_ruby";
                bool blueBtn = n == "ui_btn_sapphire";
                bool goldBtn = n == "ui_btn_gold";
                bool tealBtn = n == "ui_row_teal";
                if (!rubyBtn && !blueBtn && !goldBtn && !tealBtn) continue;
                var label = btn.GetComponentInChildren<Text>();
                if (label != null && label.text.Length > 0)
                {
                    label.color = (rubyBtn || blueBtn || tealBtn) ? cream : inkOnGold;
                    var ol = label.GetComponent<Outline>();
                    if (ol != null)
                    {
                        ol.enabled = rubyBtn || blueBtn || tealBtn;
                        ol.effectColor = new Color(0.02f, 0.02f, 0.02f, 0.9f);
                    }
                }
                var colors = btn.colors;
                colors.disabledColor = new Color(.56f, .56f, .56f, .75f);
                colors.highlightedColor = new Color(1f, .94f, .80f);
                colors.selectedColor = colors.highlightedColor;
                colors.pressedColor = new Color(.78f, .70f, .60f);
                btn.colors = colors;
                if (btn.GetComponent<UiHoverFx>() == null && btn.interactable && PlayerPrefs.GetInt("mumei.motion", 1) != 0)
                {
                    CanvasGroup glowGroup = null;
                    if (glowSprite != null && btn.transform.Find("HoverGlow") == null)
                    {
                        var glow = CreateImage(btn.transform, "HoverGlow", Vector2.zero, img.rectTransform.sizeDelta + new Vector2(36, 28));
                        glow.sprite = glowSprite;
                        glow.rectTransform.sizeDelta = img.rectTransform.sizeDelta + new Vector2(52, 40);
                        glow.color = new Color(1f, 0.95f, 0.84f, 1f);
                        glow.raycastTarget = false;
                        glow.transform.SetAsFirstSibling();
                        glowGroup = glow.gameObject.AddComponent<CanvasGroup>();
                        glowGroup.alpha = 0f;
                        glowGroup.blocksRaycasts = false;
                    }
                    var fx = btn.gameObject.AddComponent<UiHoverFx>();
                    fx.hoverScale = tealBtn ? 1.015f : 1.035f;
                    fx.Bind(glowGroup);
                }
            }

            // Separate the merchant heading from the currency badge.
            var shopGold = _mapRoot.Find("ShopGold");
            var shopHeading = _mapRoot.Find("ParchHeading");
            if (shopGold != null && shopHeading != null)
            {
                var hr = (RectTransform)shopHeading;
                hr.anchoredPosition = new Vector2(0, 235);
                hr.sizeDelta = new Vector2(440, 60);
                var gr = (RectTransform)shopGold;
                gr.anchoredPosition = new Vector2(0, 173);
                gr.sizeDelta = new Vector2(210, 36);
                var gt = shopGold.GetComponent<Text>();
                gt.fontSize = 20;
                gt.color = new Color(1f, 0.88f, 0.51f);
                const string badgeName = "ShopGoldBadge";
                if (_mapRoot.Find(badgeName) == null)
                {
                    var bi = CreateImage(_mapRoot, badgeName, gr.anchoredPosition, new Vector2(210, 38));
                    bi.sprite = sapphire;
                    bi.color = Color.white;
                    bi.raycastTarget = false;
                    bi.transform.SetSiblingIndex(shopGold.GetSiblingIndex());

                    // Make room below the currency badge by spreading the shop items downward.
                    foreach (var item in _mapRoot.GetComponentsInChildren<Button>(true))
                    {
                        var rt = item.transform as RectTransform;
                        if (rt == null || item.transform.parent != _mapRoot) continue;
                        var pos = rt.anchoredPosition;
                        if (Mathf.Approximately(pos.y, 140)) pos.y = 110;
                        else if (Mathf.Approximately(pos.y, 85)) pos.y = 55;
                        else if (Mathf.Approximately(pos.y, 20)) pos.y = _progress.MissingLimbs != 0 ? -5 : 15;
                        rt.anchoredPosition = pos;
                    }
                }
            }

            // Colored banners behind page titles + shimmer.
            PlaceBanner("ParchHeading", crimsonBanner, cream, 560, shopGold != null ? 76 : 84);
            PlaceBanner("Heading", crimsonBanner, cream, 600, 88);
            var settings = FindCaption("設定");
            if (settings != null)
            {
                settings.rectTransform.anchoredPosition = new Vector2(0, 360f - 93.5f / 1.5f);
                PlaceBannerOn(settings, crimsonBanner, cream, 650f / 1.5f, 137f / 1.5f);
            }
            var header = _mapRoot.Find("CreateHeader");
            if (header != null && azureBanner != null)
            {
                var himg = header.GetComponent<Image>();
                if (himg != null)
                {
                    if (himg.sprite != crimsonBanner) himg.sprite = azureBanner;
                    himg.color = Color.white;
                    himg.type = Image.Type.Simple;
                }
                foreach (var t in header.GetComponentsInChildren<Text>(true))
                {
                    if (t.transform.parent != header) continue;
                    t.color = cream;
                    var ol = t.GetComponent<Outline>();
                    if (ol != null) { ol.enabled = true; ol.effectColor = new Color(0.02f, 0.02f, 0.02f, 0.9f); }
                }
                if (himg != null && himg.GetComponent<UiBannerShimmerFx>() == null)
                {
                    var shim = himg.gameObject.AddComponent<UiBannerShimmerFx>();
                    shim.Bind(himg, 0.4f);
                }
            }

            // Settings / slots captions on baked jewel pages.
            foreach (var t in _mapRoot.GetComponentsInChildren<Text>(true))
            {
                if (t.transform.parent != _mapRoot) continue;
                bool dark = t.color.r < 0.45f && t.color.g < 0.35f;
                if (dark)
                {
                    t.color = cream;
                    var ol = t.GetComponent<Outline>();
                    if (ol != null)
                    {
                        ol.enabled = true;
                        ol.effectColor = new Color(0.02f, 0.02f, 0.02f, 0.9f);
                    }
                }
            }

            if (_mapRoot.Find("V16_2") != null)
            {
                var back = _mapRoot.Find("Btn_返回") as RectTransform;
                if (back != null) MakeBackIconButton(back.GetComponent<Button>());
            }

            // Keep standalone labels readable over the translucent scenic panels.
            foreach (var t in _mapRoot.GetComponentsInChildren<Text>(true))
            {
                var parentImage = t.transform.parent != null ? t.transform.parent.GetComponent<Image>() : null;
                bool panelText = t.transform.parent == _mapRoot || SpriteIs(parentImage, "ui_panel_jewel") || SpriteIs(parentImage, "ui_panel_jewel_wine");
                if (!panelText) continue;
                if (t.color.r < .55f || t.color.g < .50f) continue;
                var shadow = t.GetComponent<Shadow>();
                if (shadow == null)
                {
                    shadow = t.gameObject.AddComponent<Shadow>();
                    shadow.effectColor = new Color(0f, 0f, 0f, .85f);
                    shadow.effectDistance = new Vector2(1f, -1.5f);
                }
                else if (!shadow.enabled)
                {
                    shadow.enabled = true;
                    shadow.effectColor = new Color(0f, 0f, 0f, .85f);
                }
            }

            // Mute the settings sliders to match the antique brass palette.
            if (_mapRoot.Find("V16_3") != null)
            {
                foreach (var slider in _mapRoot.GetComponentsInChildren<Slider>(true))
                {
                    var track = slider.transform.Find("Track");
                    if (track != null && track.GetComponent<Image>() != null)
                        track.GetComponent<Image>().color = new Color(.48f, .43f, .35f, 1f);
                }
            }

            AddPageIcons();
            FinishIdentityStatusSheet();
            var serif = Resources.Load<Font>("NotoSerifTC");
            var roman = Resources.Load<Font>("Cinzel");
            foreach (var text in _mapRoot.GetComponentsInChildren<Text>(true))
            {
                if (text.text.Contains("✓")) continue;
                text.font = System.Array.TrueForAll(text.text.ToCharArray(), c => c < 128) ? roman : serif;
                if (text.color.grayscale > .65f && !text.GetComponent<IvoryGradient>())
                    text.gameObject.AddComponent<IvoryGradient>();
            }
            foreach (var image in _mapRoot.GetComponentsInChildren<Image>(true))
            {
                if (!image.sprite) continue;
                string card;
                switch (image.sprite.name)
                {
                    case "ui_panel_jewel":
                    case "ui_panel_jewel_wine":
                        image.color = new Color(1, 1, 1, PanelOpacity());
                        card = "panel";
                        break;
                    case "ui_row_teal":
                    case "ui_btn_sapphire": card = "row"; break;
                    case "ui_btn_gold": card = "light"; break;
                    case "ui_btn_ruby": card = image.name.StartsWith("Btn_襲擊") ? "danger" : "active"; break;
                    default: continue;
                }
                image.overrideSprite = LoadUiSprite("ui_card_" + card);
                image.type = Image.Type.Sliced;
                image.pixelsPerUnitMultiplier = 1;
            }

        }

        Text FindCaption(string value)
        {
            foreach (var t in _mapRoot.GetComponentsInChildren<Text>(true))
                if (t.text == value && t.transform.parent == _mapRoot) return t;
            return null;
        }

        void PlaceBanner(string objectName, Sprite banner, Color textColor, float w, float h)
        {
            var tr = _mapRoot.Find(objectName);
            if (tr == null) return;
            var text = tr.GetComponent<Text>();
            if (text == null) return;
            PlaceBannerOn(text, banner, textColor, w, h);
        }

        void PlaceBannerOn(Text text, Sprite banner, Color textColor, float w, float h)
        {
            if (banner == null || text == null) return;
            string bannerName = "RichBanner_" + text.gameObject.name;
            var existing = _mapRoot.Find(bannerName);
            Image img;
            if (existing != null)
            {
                img = existing.GetComponent<Image>();
            }
            else
            {
                img = CreateImage(_mapRoot, bannerName, text.rectTransform.anchoredPosition, new Vector2(w, h));
                img.transform.SetSiblingIndex(text.transform.GetSiblingIndex());
            }
            img.sprite = banner;
            img.color = Color.white;
            img.raycastTarget = false;
            text.color = textColor;
            var ol = text.GetComponent<Outline>();
            if (ol != null) { ol.enabled = true; ol.effectColor = new Color(0.15f, 0.04f, 0.04f, 0.75f); }
            if (img.GetComponent<UiBannerShimmerFx>() == null && PlayerPrefs.GetInt("mumei.motion", 1) != 0)
            {
                var shim = img.gameObject.AddComponent<UiBannerShimmerFx>();
                shim.Bind(img, text.GetInstanceID() * 0.01f);
            }
        }
    }
}
