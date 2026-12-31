using UnityEngine;
using UnityEngine.UI;

namespace Mumei
{
    public partial class GameBootstrap
    {
        void MakeBackIconButton(Button button) => MakeStepIcon(button, false);

        void MakeStepIcon(Button button, bool forward)
        {
            if (button == null) return;
            var sprite = LoadUiSprite("ui_pageico_back");
            if (sprite == null) return;
            var rt = (RectTransform)button.transform;
            float y = _mapRoot.Find("V16_2") != null || _mapRoot.Find("V16_3") != null ? -301f : -311f;
            rt.anchoredPosition = new Vector2(forward ? 550f : -550f, y);
            if (forward) rt.localRotation = Quaternion.Euler(0, 0, 180);
            rt.sizeDelta = new Vector2(66f, 66f);
            var image = button.image;
            image.sprite = sprite;
            image.type = Image.Type.Simple;
            image.preserveAspect = true;
            image.color = Color.white;

            var label = button.transform.Find("Label");
            if (label != null) label.gameObject.SetActive(false);

            var glowTransform = button.transform.Find("HoverGlow") as RectTransform;
            if (glowTransform == null)
            {
                var glow = CreateImage(button.transform, "HoverGlow", Vector2.zero, new Vector2(94, 94));
                glowTransform = glow.rectTransform;
                glow.transform.SetAsFirstSibling();
            }
            var glowImage = glowTransform.GetComponent<Image>();
            glowImage.sprite = LoadUiSprite("ui_pageico_backglow") ?? LoadUiSprite("ui_btn_glow");
            glowImage.preserveAspect = true;
            glowImage.raycastTarget = false;
            glowImage.color = new Color(1f, .88f, .68f, .85f);
            glowTransform.sizeDelta = new Vector2(94, 94);
            var group = glowTransform.GetComponent<CanvasGroup>();
            if (group == null)
            {
                group = glowTransform.gameObject.AddComponent<CanvasGroup>();
                group.alpha = 0f;
            }
            group.blocksRaycasts = false;
            group.interactable = false;

            var colors = button.colors;
            colors.normalColor = Color.white;
            colors.highlightedColor = Color.white;
            colors.pressedColor = new Color(.88f, .85f, .78f, 1f);
            colors.disabledColor = Color.white;
            button.colors = colors;
            if (button.GetComponent<UiHoverFx>() == null)
            {
                var fx = button.gameObject.AddComponent<UiHoverFx>();
                fx.hoverScale = 1.24f;
                fx.Bind(group);
            }
        }

        Image PutPageIcon(Transform parent, string name, string key, Vector2 position, float size, bool ink = false)
        {
            if (parent == null || string.IsNullOrEmpty(key)) return null;
            var sprite = LoadUiSprite("ui_pageico_" + key + (ink ? "_ink" : ""));
            if (sprite == null) sprite = LoadUiSprite("ui_pageico_" + key);
            if (sprite == null) return null;
            var existing = parent.Find(name);
            Image image;
            if (existing != null) image = existing.GetComponent<Image>();
            else
            {
                image = CreateImage(parent, name, position, new Vector2(size, size));
            }
            image.rectTransform.anchoredPosition = position;
            image.rectTransform.sizeDelta = new Vector2(size, size);
            image.sprite = sprite;
            image.type = Image.Type.Simple;
            image.preserveAspect = true;
            image.color = Color.white;
            image.raycastTarget = false;
            return image;
        }

        static Vector2 PageCenter(RectTransform rt)
        {
            var parent = rt.parent;
            return (Vector2)parent.InverseTransformPoint(rt.TransformPoint(rt.rect.center));
        }

        static bool PageUsesInk(Text t)
        {
            var parent = t.transform.parent != null ? t.transform.parent.GetComponent<Image>() : null;
            if (SpriteIs(parent, "ui_btn_gold") || SpriteIs(parent, "ui_btn_parchment") || SpriteIs(parent, "ui_brass")) return true;
            if (SpriteIs(parent, "ui_btn_ruby") || SpriteIs(parent, "ui_btn_sapphire") || SpriteIs(parent, "ui_row_teal")) return false;
            return t.color.r < .45f && t.color.g < .4f;
        }

        // Attach decorative art to the text so each label has one stable, independent icon.
        void DecoratePageText(Text t, string key, float size = 32f, bool trailing = false, float gap = 9f)
        {
            if (t == null || string.IsNullOrEmpty(key)) return;
            var existing = t.transform.Find("PageIcon");
            bool ink = PageUsesInk(t);
            if (existing != null)
            {
                var previous = existing.GetComponent<Image>();
                if (previous != null)
                {
                    var updated = LoadUiSprite("ui_pageico_" + key + (ink ? "_ink" : ""));
                    if (updated != null) previous.sprite = updated;
                }
                return;
            }

            var rt = t.rectTransform;
            bool left = t.alignment == TextAnchor.MiddleLeft || t.alignment == TextAnchor.UpperLeft || t.alignment == TextAnchor.LowerLeft;
            float width = Mathf.Min(t.preferredWidth, rt.rect.width);
            float available = rt.rect.width - size - gap - 12f;
            var parentButton = t.transform.parent != null ? t.transform.parent.GetComponent<Button>() : null;
            if (parentButton != null && !left && t.preferredWidth > available && available > 20f)
            {
                t.resizeTextForBestFit = true;
                t.resizeTextMaxSize = t.fontSize;
                t.resizeTextMinSize = Mathf.Max(12, t.fontSize - 3);
            }

            float iconX;
            if (left)
            {
                // Left-aligned labels: shift text right and put the icon in the freed space.
                float shift = size + gap;
                rt.anchoredPosition += new Vector2(shift, 0);
                rt.sizeDelta = new Vector2(Mathf.Max(40f, rt.sizeDelta.x), rt.sizeDelta.y);
                float leftEdge = rt.rect.xMin;
                iconX = leftEdge - gap - size * .5f;
            }
            else
            {
                float groupWidth = Mathf.Min(t.preferredWidth, Mathf.Max(available, 20f));
                if (t.preferredWidth <= available) groupWidth = t.preferredWidth;
                float shift = (size + gap) * .5f;
                float center = rt.rect.center.x;
                if (trailing)
                {
                    rt.anchoredPosition -= new Vector2(shift, 0);
                    
                    // Resize keeps the center; compensate below by using the new local center.
                    iconX = rt.rect.center.x + groupWidth * .5f + gap + size * .5f;
                }
                else
                {
                    rt.anchoredPosition += new Vector2(shift, 0);
                    
                    iconX = rt.rect.center.x - groupWidth * .5f - gap - size * .5f;
                }
            }
            PutPageIcon(t.transform, "PageIcon", key, new Vector2(iconX, rt.rect.center.y), size, ink);
        }

        void PageButtonIcon(string label, string key, float size = 32f, bool trailing = false)
        {
            var b = _mapRoot.Find("Btn_" + label);
            if (b == null) return;
            var l = b.Find("Label");
            if (l != null) DecoratePageText(l.GetComponent<Text>(), key, size, trailing);
        }

        void PageChildLabelIcon(Transform panel, string name, string key, float size = 30f, float gap = 9f)
        {
            if (panel == null) return;
            var tr = panel.Find(name);
            if (tr != null) DecoratePageText(tr.GetComponent<Text>(), key, size, false, gap);
        }

        static string BackstoryIcon(string s)
        {
            if (s.StartsWith("鐵匠")) return "anvil";
            if (s.StartsWith("邊境")) return "compass";
            if (s.StartsWith("江湖")) return "potion";
            if (s.StartsWith("逃亡")) return "sword";
            if (s.StartsWith("私藏")) return "sword";
            if (s.StartsWith("頂撞")) return "helm";
            if (s.StartsWith("劫糧")) return "bag";
            if (s.StartsWith("冤獄")) return "chains";
            if (s.StartsWith("赤手")) return "swords";
            if (s.StartsWith("偷走")) return "key";
            if (s.StartsWith("扯斷")) return "chains";
            return "scroll";
        }

        void CreationIcons(Transform parent, int step, Vector2 center)
        {
            string[] keys = { "mask", "book", "banner" };
            for (int i = 0; i < keys.Length; i++)
            {
                var pos = center + Vector2.right * ((i - 1) * 98);
                bool active = i + 1 == step;
                if (i > 0)
                    StatusImage(parent, "Link", pos - Vector2.right * 49, new Vector2(28, 2), "ui_status_white", StatusGold);
                var badge = StatusImage(parent, "Step" + i, pos, Vector2.one * (active ? 64 : 50),
                    active ? "ui_card_active" : "ui_card_row", Color.white);
                badge.type = Image.Type.Sliced;
                var icon = PutPageIcon(badge.transform, "Symbol", keys[i], Vector2.zero, active ? 51 : 38);
                if (i + 1 > step && icon) icon.color = new Color(1, 1, 1, .52f);
                if (i + 1 < step)
                    StatusText(badge.transform, "Done", 20, TextAnchor.MiddleCenter, new Vector2(21, -15), Vector2.one * 28, "✓", GoldText);
            }
        }

        void AddPageIcons()
        {
            if (_mapRoot == null) return;
            var back = _mapRoot.Find("Btn_返回");
            if (back != null && (_mapRoot.Find("V16_2") != null || _mapRoot.Find("V16_3") != null || _mapRoot.Find("CreateHeader") != null))
                MakeBackIconButton(back.GetComponent<Button>());

            if (_mapRoot.Find("V16_2") != null)
            {
                DecoratePageText(FindCaption("載入遊戲"), "book", 42f);
                DecoratePageText(FindCaption("選擇新旅途存檔"), "compass", 42f);
                foreach (var b in _mapRoot.GetComponentsInChildren<Button>(true))
                {
                    if (b.transform.parent != _mapRoot) continue;
                    var l = b.transform.Find("Label");
                    var t = l != null ? l.GetComponent<Text>() : null;
                    if (t == null) continue;
                    var rt = (RectTransform)b.transform;
                    if (b.name.StartsWith("Btn_卷宗"))
                    {
                        bool empty = t.text.Contains("空白");
                        if (empty)
                            PutPageIcon(b.transform, "PageIcon_Slot", "scroll", new Vector2(-rt.rect.width * .5f + 54f, 0), 54f, PageUsesInk(t));
                        PutPageIcon(b.transform, "PageIcon_Trail", empty ? "quill" : "compass", new Vector2(rt.rect.width * .5f - 54f, 0), 48f, PageUsesInk(t));
                    }
                    else if (t.text == "載入遊戲" || t.text == "選擇新旅途存檔")
                    {
                        DecoratePageText(t, t.text == "載入遊戲" ? "book" : "compass", 32f);
                    }
                }
            }

            if (_mapRoot.Find("V16_3") != null)
            {
                DecoratePageText(FindCaption("設定"), "anvil", 40f);
                PageButtonIcon("全螢幕", "display", 29f);
                PageButtonIcon("視窗", "display", 29f);
                var lang = FindCaption("繁體中文");
                if (lang != null) DecoratePageText(lang, "quill", 36f);
            }

            var header = _mapRoot.Find("CreateHeader");
            if (header != null)
            {
                var title = header.Find("Title").GetComponent<Text>();
                var sub = header.Find("Sub").GetComponent<Text>();
                if (header.Find("PageIcon_Header") == null)
                {
                    title.rectTransform.anchoredPosition += new Vector2(56f, 0);
                    sub.rectTransform.anchoredPosition += new Vector2(71f, 0);
                }
                PutPageIcon(header, "PageIcon_Header", _mapRoot.Find("BannerControls") ? "banner" : "book", new Vector2(-525f, 0), 50f);
                foreach (Transform child in _mapRoot)
                {
                    var b = child.GetComponent<Button>();
                    if (b == null || child.GetComponent<RectTransform>().anchoredPosition.y > -280f || child == back) continue;
                    var l = child.Find("Label");
                    if (l == null) continue;
                    var t = l.GetComponent<Text>();
                    if (t == null) continue;
                    if (t.text.Contains("出發"))
                    {
                        if (t.text.EndsWith(" →")) t.text = t.text.Substring(0, t.text.Length - 2);
                        DecoratePageText(t, "forward", 36f, true, 9f);
                    }
                }
            }

            var form = _mapRoot.Find("FormCard");
            if (form != null)
            {
                PageChildLabelIcon(form, "NameLbl", "quill", 34f, 12f);
                PageChildLabelIcon(form, "MaskLbl", "mask", 34f, 12f);
                PageChildLabelIcon(form, "L_髮型樣式", "comb", 34f, 12f);
                PageChildLabelIcon(form, "L_鬍鬚樣式", "razor", 34f, 12f);
                PageChildLabelIcon(form, "L_膚色基調", "profile", 34f, 12f);
                PageChildLabelIcon(form, "L_面部傷疤", "bandage", 34f, 12f);
            }

            foreach (Transform child in _mapRoot)
            {
                if (!child.name.StartsWith("QCol_")) continue;
                string headingIcon = child.name.Contains("入獄前身份") ? "profile" : child.name.Contains("入罪緣由") ? "scroll" : "lantern";
                PageChildLabelIcon(child, "H", headingIcon, 38f, 10f);
                foreach (var b in child.GetComponentsInChildren<Button>(true))
                {
                    var l = b.transform.Find("Label");
                    var t = l != null ? l.GetComponent<Text>() : null;
                    if (t == null) continue;
                    var rt = (RectTransform)b.transform;
                    rt.sizeDelta = new Vector2(348f, rt.sizeDelta.y);
                    if (b.transform.Find("ChoiceIcon") != null) continue;
                    int split = t.text.IndexOf('（');
                    if (split < 0) continue;
                    bool selected = SpriteIs(b.image, "ui_btn_ruby");
                    PutPageIcon(b.transform, "ChoiceIcon", BackstoryIcon(t.text), new Vector2(-135, 0), 56, !selected);
                    string detail = t.text.Substring(split + 1).TrimEnd('）');
                    t.text = t.text.Substring(0, split);
                    t.alignment = TextAnchor.MiddleLeft;
                    t.fontSize = 20;
                    t.rectTransform.sizeDelta = new Vector2(254, 30);
                    t.rectTransform.anchoredPosition = new Vector2(31, 13);
                    var effect = CreateText(b.transform, "Effect", 15, TextAnchor.MiddleLeft,
                        new Vector2(31, -14), new Vector2(254, 24), detail);
                    effect.color = selected ? CreamText : Ink;
                    effect.raycastTarget = false;
                    if (selected)
                    {
                        var check = CreateText(b.transform, "Selected", 21, TextAnchor.MiddleCenter,
                            new Vector2(145, 13), new Vector2(32, 30), "✓");
                        check.color = GoldText;
                        check.raycastTarget = false;
                    }
                }
            }

            var controls = _mapRoot.Find("BannerControls");
            if (controls != null)
            {
                string[] labels = { "LShape", "LDye", "LCrest", "LMetal" };
                string[] keys = { "banner", "potion", "shield", "anvil" };
                for (int i = 0; i < labels.Length; i++)
                {
                    var tr = controls.Find(labels[i]);
                    if (tr == null) continue;
                    var t = tr.GetComponent<Text>();
                    var c = PageCenter(t.rectTransform);
                    // Keep the four banner descriptions clear of the first control column.
                    float iconX = -257f;
                    t.alignment = TextAnchor.MiddleLeft;
                    t.rectTransform.anchoredPosition = new Vector2(-237f + t.rectTransform.rect.width * .5f, c.y);
                    PutPageIcon(controls, "PageIcon_" + labels[i], keys[i], new Vector2(iconX, c.y), 31f);
                }
                var random = controls.Find("Btn_隨機戰旗");
                if (random != null) PageChildLabelIcon(random, "Label", "dice", 32f);
            }

            if (_mapRoot.Find("BagScenery") != null)
            {
                string[] slots = { "Helmet", "Armor", "Underclothes", "Shield", "Boots" };
                string[] keys = { "helm", "armor", "tunic", "shield", "boots" };
                for (int i = 0; i < slots.Length; i++)
                    PageChildLabelIcon(_mapRoot.Find(slots[i]), "Slot", keys[i], 38f, 12f);

                var gear = _mapRoot.Find("GearTitle") as RectTransform;
                if (gear != null)
                {
                    var gt = gear.GetComponent<Text>();
                    var c = PageCenter(gear);
                    PutPageIcon(_mapRoot, "PageIcon_Gear", "sword", new Vector2(c.x - gt.preferredWidth * .5f - 21f, c.y - 2f), 28f);
                }
                var pack = _mapRoot.Find("PackTitle") as RectTransform;
                if (pack != null)
                {
                    if (_mapRoot.Find("PageIcon_Pack") == null)
                        pack.anchoredPosition += new Vector2(40f, 0);
                    var c = PageCenter(pack);
                    PutPageIcon(_mapRoot, "PageIcon_Pack", "bag", new Vector2(c.x - pack.rect.width * .5f - 20f, c.y - 2f), 30f);
                }
                PageButtonIcon("返回地圖", "compass", 31f);

            }

            if (_mapRoot.Find("ShopGold") != null)
            {
                var gold = _mapRoot.Find("ShopGold").GetComponent<Text>();
                DecoratePageText(gold, "coins", 30f, false, 8f);
                foreach (var b in _mapRoot.GetComponentsInChildren<Button>(true))
                {
                    if (b.transform.parent != _mapRoot) continue;
                    var l = b.transform.Find("Label");
                    var t = l != null ? l.GetComponent<Text>() : null;
                    if (t == null) continue;
                    string s = t.text;
                    string key = null;
                    if (s.StartsWith("銅脊鐵盔")) key = "helm";
                    else if (s.StartsWith("暮鋼札甲")) key = "armor";
                    else if (s.StartsWith("木刀")) key = "sword";
                    else if (s.StartsWith("圓盾")) key = "shield";
                    else if (s.StartsWith("再生藥")) key = "potion";
                    else if (s == "離開") key = "door";
                    else if (s.StartsWith("襲擊商人")) key = "swords";
                    if (key == null) continue;
                    int price = s.IndexOfAny(new[] { '(', '（' });
                    if (price > 0 && (s.EndsWith("金)") || s.EndsWith("金）")))
                    {
                        PutPageIcon(b.transform, "Goods", key, new Vector2(-99, 0), 44, true);
                        PutPageIcon(b.transform, "Currency", "coins", new Vector2(62, 0), 28, true);
                        t.rectTransform.sizeDelta = new Vector2(116, 40);
                        t.rectTransform.anchoredPosition = new Vector2(-15, 0);
                        t.alignment = TextAnchor.MiddleLeft;
                        t.text = s.Substring(0, price).TrimEnd();
                        var cost = CreateText(b.transform, "Price", 19, TextAnchor.MiddleCenter,
                            new Vector2(98, 0), new Vector2(40, 36), s.Substring(price + 1, s.Length - price - 3));
                        cost.color = Ink;
                        cost.raycastTarget = false;
                    }
                    else if (!b.transform.Find("Goods")) DecoratePageText(t, key, 36f, false, 12f);
                }
                DecorateHeading("ParchHeading", "coins", 46f, -1);
            }

            if (_mapRoot.Find("Need") != null || _mapRoot.Find("EventResult") != null)
            {
                var h = _mapRoot.Find("ParchHeading");
                string title = h != null ? h.GetComponent<Text>().text : "";
                string key = "lantern";
                if (title.Contains("受傷") || title.Contains("旅人")) key = "bandage";
                else if (title.Contains("墳") || title.Contains("墓") || title.Contains("死")) key = "broken";
                else if (title.Contains("寶") || title.Contains("商")) key = "coins";
                DecorateHeading("ParchHeading", key, 46f, -1);
                var panel = _mapRoot.Find("ParchPanel");
                if (panel != null)
                {
                    var seal = PutPageIcon(panel, "EventSeal", key, new Vector2(0, -53), 104);
                    if (seal != null) seal.color = new Color(1f, .87f, .57f, .32f);
                }
                var need = _mapRoot.Find("Need");
                if (need != null) DecoratePageText(need.GetComponent<Text>(), "dice", 29f, false, 10f);
                PageButtonIcon("擲行動骰", "dice", 34f);
                PageButtonIcon("繼續", "compass", 31f);
                PageButtonIcon("迎戰", "swords", 32f);
            }

            if (_mapRoot.Find("OverHint") != null)
            {
                PutPageIcon(_mapRoot, "PageIcon_Ending", "broken", new Vector2(-215f, 65f), 92f);
                PutPageIcon(_mapRoot, "PageIcon_EndingLantern", "lantern", new Vector2(215f, 65f), 88f);
                PageButtonIcon("讀取戰前存檔", "scroll", 33f);
                PageButtonIcon("回標題", "door", 31f);
            }

            var heading = _mapRoot.Find("Heading");
            var parch = _mapRoot.Find("ParchHeading");
            string dialogTitle = heading != null ? heading.GetComponent<Text>().text :
                parch != null ? parch.GetComponent<Text>().text : "";
            if (dialogTitle == "銘兵歸還")
            {
                string hn = heading != null ? "Heading" : "ParchHeading";
                DecorateHeading(hn, "banner", 44f, -1);
                if (_mapRoot.Find("WinBody") != null)
                    PutPageIcon(_mapRoot, "PageIcon_Ending", "swords", new Vector2(0, 121f), 58f);
                else
                    PutPageIcon(_mapRoot, "PageIcon_Ending", "swords", new Vector2(0, 20f), 112f);
                PageButtonIcon("回標題", "door", 32f);
            }
            else if (_mapRoot.Find("Panel") != null && heading != null)
            {
                bool overwrite = dialogTitle.Contains("覆蓋");
                if (overwrite)
                    PutPageIcon(_mapRoot, "PageIcon_Confirm", "scroll", new Vector2(0, 126f), 88f);
                DecorateHeading("Heading", overwrite ? "quill" : "scroll", 40f, -1);
                PageButtonIcon("確認新旅途", "quill", 34f);
                PageButtonIcon("返回選擇卷宗", "book", 34f);
                PageButtonIcon("回標題", "door", 34f);
            }
        }

        void DecorateHeading(string name, string key, float size, int side)
        {
            var tr = _mapRoot.Find(name);
            if (tr == null) return;
            var t = tr.GetComponent<Text>();
            if (t == null) return;
            if (tr.Find("PageIcon") != null) return;
            float width = t.preferredWidth;
            float gap = 14f;
            tr.GetComponent<RectTransform>().anchoredPosition += new Vector2((size + gap) * .5f, 0);
            var c = t.rectTransform.rect.center;
            float x = c.x + side * (width * .5f + gap + size * .5f);
            PutPageIcon(tr, "PageIcon", key, new Vector2(x, c.y - 2f), size, false);
        }

    }
}
