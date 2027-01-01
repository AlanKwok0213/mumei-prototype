using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace Mumei
{
    public partial class GameBootstrap
    {
        static string BaseIconKey(string id)
        {
            if (string.IsNullOrEmpty(id)) return "wooden_blade";
            if (id == "starter_japanese") return "wooden_blade";
            foreach (var pref in new[] { "bandage", "potion", "regen_potion" })
                if (id.StartsWith(pref + "_")) return pref;
            return id;
        }

        void ShowBag()
        {
            if (_mapRoot.Find("MapBagPopup") != null) return;
            var shade = CreateImage(_mapRoot, "MapBagPopup", Vector2.zero, new Vector2(1280, 720));
            shade.color = new Color(.02f, .03f, .06f, .58f);
            shade.raycastTarget = true;
            var panel = CreateImage(shade.transform, "BagPanel", Vector2.zero, new Vector2(1160, 416));
            panel.sprite = LoadUiSprite("ui_card_panel");
            panel.type = Image.Type.Sliced;
            var title = CreateImage(panel.transform, "Title", new Vector2(0, 161), new Vector2(320, 64));
            title.sprite = LoadUiSprite("ui_banner_crimson");
            CreateText(title.transform, "Label", 23, TextAnchor.MiddleCenter, Vector2.zero, new Vector2(280, 44), "裝備與行囊").color = Color.white;
            var close = CreateButton(panel.transform, "收起行囊", new Vector2(522, 164), new Vector2(56, 56), () =>
            {
                SaveMapCheckpoint();
                shade.gameObject.SetActive(false);
                Destroy(shade.gameObject);
            });
            close.image.sprite = LoadUiSprite("ui_status_chev_l");
            close.image.preserveAspect = true;
            close.image.rectTransform.sizeDelta = Vector2.one * 66;
            close.transform.Find("Label").gameObject.SetActive(false);
            close.image.rectTransform.anchoredPosition = new Vector2(522, 164);
            DrawInventory(panel.transform, false);
        }

        void DrawInventory(Transform parent, bool battle)
        {
            _progress.ArrangeInventory();
            bool unlocked = !battle || _combat.Phase == CombatPhase.PlayerRoll;
            float step = battle ? 40 : 48;
            float top = 66;
            float left = battle ? -304 : -444;
            float right = left + 6 * step + 28;
            string role = _progress.HasJob ? (_progress.Job.Id == "warden" ? "守衛" : "藥師") : (_progress.IsUnarmed ? "空手拳擊" : "無銘之徒");
            int weapons = _progress.Positions.FindAll(p => p.Area == Storage.Gear && p.Id != _progress.Job?.Id).Count;

            var gt = CreateText(parent, "GearTitle", 17, TextAnchor.MiddleCenter, new Vector2(left + 2.5f * step, top + 38), new Vector2(280, 30),
                $"裝備　·　{role}　武器 {weapons}/{_progress.WeaponCapacity}");
            StyleParchmentLabel(gt, true);
            var pt = CreateText(parent, "PackTitle", 17, TextAnchor.MiddleLeft, new Vector2(right + 14, top + 38), new Vector2(76, 30), "行囊");
            StyleParchmentLabel(pt, true);
            var hint = CreateText(parent, "PackHint", 14, TextAnchor.MiddleCenter, new Vector2(right + 7.2f * step, top + 38), new Vector2(520, 30),
                unlocked ? "拖曳換裝　·　點擊消耗品立即使用　·　無武器自動轉空手拳擊" : "擲骰後鎖定　·　下回合可調整");
            StyleParchmentLabel(hint);
            if (!battle) gt.color = pt.color = hint.color = Color.white;

            ItemPosition moving = null;
            Image dragged = null;
            Vector2 origin = default, offset = default;
            int dx = 0, dy = 0;

            Vector2 Local(PointerEventData data)
            {
                RectTransformUtility.ScreenPointToLocalPointInRectangle((RectTransform)parent, data.position, data.pressEventCamera, out var point);
                return point;
            }
            void Bind(Image image, EventTriggerType type, UnityEngine.Events.UnityAction<BaseEventData> callback)
            {
                var trigger = image.GetComponent<EventTrigger>() ?? image.gameObject.AddComponent<EventTrigger>();
                var entry = new EventTrigger.Entry { eventID = type };
                entry.callback.AddListener(callback);
                trigger.triggers.Add(entry);
            }
            void RefreshAfterChange()
            {
                if (!battle)
                {
                    var popup = parent.parent;
                    popup.SetParent(null, false);
                    popup.gameObject.SetActive(false);
                    Destroy(popup.gameObject);
                    ShowBag();
                    return;
                }
                _combat.SyncPlayerEquipment();
                RefreshCombatView();
                OpenBattleBagOverlay();
            }
            void Target(Image image, Storage area, int x, int y)
            {
                Bind(image, EventTriggerType.Drop, _ =>
                {
                    if (moving == null) return;
                    if (!_progress.MoveItem(moving.Id, area, x - dx, y - dy))
                    {
                        hint.text = "無法放置　·　請檢查空間、類型及武器上限";
                        return;
                    }
                    RefreshAfterChange();
                });
            }

            // 3D Recessed Aged-Leather Backpack Grid Cells
            if (!battle)
            {
                var divider = CreateImage(parent, "Divider", new Vector2(right-step*.5f-14, top-step*2), new Vector2(3,step*5));
                divider.color = new Color(.99f,.77f,.37f);
                divider.raycastTarget = false;
            }
            var cellSprite = battle ? LoadUiSprite("ui_leather_cell") : null;
            Vector2 Cell(Storage area, float x, float y) => new Vector2((area == Storage.Pack ? right : left) + x * step, top - y * step);
            foreach (var area in new[] { Storage.Gear, Storage.Pack })
                for (int y = 0; y < PlayerProgress.Rows; y++)
                    for (int x = 0; x < PlayerProgress.Columns(area); x++)
                    {
                        if (!PlayerProgress.IsCell(area, x, y)) continue;
                        var cell = CreateImage(parent, $"{area}_{x}_{y}", Cell(area, x, y), Vector2.one * (step - 1));
                        if (!battle)
                        {
                            cell.rectTransform.sizeDelta = Vector2.one * (step - 2);
                            cell.color = area == Storage.Gear ? new Color(.18f,.34f,.49f) : new Color(.12f,.35f,.32f);
                        }
                        else if (cellSprite != null)
                        {
                            cell.sprite = cellSprite;
                            cell.color = Color.white;
                        }
                        else
                        {
                            cell.color = new Color(.14f, .10f, .07f, 1f);
                        }
                        Target(cell, area, x, y);
                    }

            // Larger, sharper ornate equipment slot cards on the left column
            var wearSlots = new[] { Storage.Helmet, Storage.Armor, Storage.Underclothes, Storage.Shield, Storage.Boots };
            string SlotLabel(Storage s)
            {
                switch (s)
                {
                    case Storage.Helmet: return "頭盔";
                    case Storage.Armor: return "護甲";
                    case Storage.Underclothes: return "內衫";
                    case Storage.Shield: return "盾牌";
                    case Storage.Boots: return "靴履";
                    default: return "";
                }
            }
            Vector2 Wear(Storage area)
            {
                int n = System.Array.IndexOf(wearSlots, area);
                return battle ? new Vector2(-468, 66 - 52 * n) : new Vector2(left-step, top-step*n);
            }
            var slotSize = battle ? new Vector2(168, 48) : Vector2.one * (step - 4);
            foreach (var area in wearSlots)
            {
                var slot = CreateImage(parent, area.ToString(), Wear(area), slotSize);
                if (!battle)
                {
                    slot.rectTransform.sizeDelta = Vector2.one * (step - 2);
                    slot.color = new Color(.45f,.26f,.42f);
                    Target(slot, area, 0, 0);
                    continue;
                }
                OrnateButton(slot, "iron");
                var st = CreateText(slot.transform, "Slot", 15, TextAnchor.MiddleCenter, Vector2.zero, slotSize, SlotLabel(area));
                StyleParchmentLabel(st, true);
                st.raycastTarget = false;
                Target(slot, area, 0, 0);
            }

            foreach (var p in _progress.Positions)
            {
                var item = _progress.Inventory.Find(i => i.Id == p.Id);
                if (item == null) continue;
                bool grid = p.Area == Storage.Gear || p.Area == Storage.Pack;
                var pos = grid ? Cell(p.Area, p.X + (item.Width - 1) * .5f, p.Y + (item.Height - 1) * .5f) : Wear(p.Area);
                var size = grid ? new Vector2(item.Width * step - 4, item.Height * step - 4) : slotSize;
                var tile = CreateImage(parent, "Item_" + item.Id, pos, size);
                if (battle) OrnateButton(tile, item.IsConsumable ? "parchment" : item.IsJob ? "crimson" : "iron");
                else tile.color = item.IsConsumable ? new Color(.22f,.68f,.49f) :
                    item.IsJob ? new Color(.83f,.31f,.31f) : new Color(.32f,.54f,.8f);
                bool wide = size.x > size.y * 1.5f;
                float iconSize = wide ? size.y - 8 : size.y - 18;
                var icon = CreateImage(tile.transform, "Insignia", wide ? new Vector2((iconSize - size.x) * .5f + 12, 0) : new Vector2(0, 6), Vector2.one * iconSize);
                icon.sprite = LoadSprite("gear_" + BaseIconKey(item.Id));
                icon.preserveAspect = true;
                icon.raycastTarget = false;
                var label = CreateText(tile.transform, "Name", 14, TextAnchor.MiddleCenter,
                    wide ? new Vector2(iconSize * .5f + 4, 0) : new Vector2(0, 9 - size.y * .5f),
                    new Vector2(wide ? size.x - iconSize - 16 : size.x - 4, 18), item.NameZh);
                StyleParchmentLabel(label);
                label.resizeTextForBestFit = true;
                label.resizeTextMaxSize = 14;
                label.resizeTextMinSize = 8;
                label.raycastTarget = false;
                if (!battle)
                {
                    label.gameObject.SetActive(false);
                    icon.rectTransform.anchoredPosition = Vector2.zero;
                    icon.rectTransform.sizeDelta = size - Vector2.one * 4;
                }

                Bind(tile, EventTriggerType.PointerEnter, _ =>
                {
                    if (moving == null && unlocked) hint.text = item.NameZh + "　·　" + item.DescriptionZh;
                });

                if (!unlocked) continue;

                if (item.IsConsumable)
                {
                    string itemId = item.Id;
                    string itemName = item.NameZh;
                    Bind(tile, EventTriggerType.PointerClick, _ =>
                    {
                        if (moving != null) return;
                        if (_progress.UseConsumable(itemId))
                        {
                            if (battle && _combat.Player != null)
                            {
                                _combat.Player.Hp = _progress.Hp;
                                _combat.Player.MissingLimbs = _progress.MissingLimbs;
                            }
                            Toast("已使用【" + itemName + "】");
                            RefreshStatus();
                            RefreshAfterChange();
                        }
                    });
                }

                Bind(tile, EventTriggerType.BeginDrag, e =>
                {
                    if (moving != null) return;
                    moving = p;
                    dragged = tile;
                    origin = pos;
                    offset = Local((PointerEventData)e) - pos;
                    dx = grid ? Mathf.Clamp(Mathf.FloorToInt((offset.x + size.x / 2) / step), 0, item.Width - 1) : 0;
                    dy = grid ? Mathf.Clamp(Mathf.FloorToInt((size.y / 2 - offset.y) / step), 0, item.Height - 1) : 0;
                    tile.raycastTarget = false;
                    tile.transform.SetAsLastSibling();
                });
                Bind(tile, EventTriggerType.Drag, e =>
                {
                    if (dragged == tile) tile.rectTransform.anchoredPosition = Local((PointerEventData)e) - offset;
                });
                Bind(tile, EventTriggerType.EndDrag, _ =>
                {
                    if (dragged != tile) return;
                    tile.rectTransform.anchoredPosition = origin;
                    tile.raycastTarget = true;
                    moving = null;
                    dragged = null;
                });
            }
        }

        void DrawBattleDockInventory()
        {
            if (_progress == null || _diceRoot == null) return;
            _progress.ArrangeInventory();
            const float step = 38f;
            const float gearLeft = 240f;
            const float packLeft = 534f;
            const float gridTop = 520f;
            bool unlocked = _combat == null || _combat.Phase == CombatPhase.PlayerRoll;

            Vector2 Cell(Storage area, float x, float y)
            {
                float left = area == Storage.Pack ? packLeft : gearLeft;
                float px = left + (x + 0.5f) * step;
                float py = gridTop + (y + 0.5f) * step;
                return new Vector2(px - 640f, 360f - py);
            }

            ItemPosition moving = null;
            Image dragged = null;
            Vector2 origin = default, offset = default;
            int dx = 0, dy = 0;

            Vector2 Local(PointerEventData data)
            {
                RectTransformUtility.ScreenPointToLocalPointInRectangle((RectTransform)_diceRoot, data.position, data.pressEventCamera, out var point);
                return point;
            }
            void Bind(Image image, EventTriggerType type, UnityEngine.Events.UnityAction<BaseEventData> callback)
            {
                var trigger = image.GetComponent<EventTrigger>() ?? image.gameObject.AddComponent<EventTrigger>();
                var entry = new EventTrigger.Entry { eventID = type };
                entry.callback.AddListener(callback);
                trigger.triggers.Add(entry);
            }
            void RefreshAfterChange()
            {
                if (_combat != null) _combat.SyncPlayerEquipment();
                RefreshCombatView();
                BuildDiceButtons();
            }

            foreach (var area in new[] { Storage.Gear, Storage.Pack })
            for (int y = 0; y < PlayerProgress.Rows; y++)
            for (int x = 0; x < PlayerProgress.Columns(area); x++)
            {
                if (!PlayerProgress.IsCell(area, x, y)) continue;
                var cell = CreateImage(_diceRoot, $"Dock_{area}_{x}_{y}", Cell(area, x, y), Vector2.one * (step - 2f));
                cell.color = Color.clear;
                int cx = x, cy = y;
                Storage carea = area;
                Bind(cell, EventTriggerType.Drop, _ =>
                {
                    if (moving == null) return;
                    if (!_progress.MoveItem(moving.Id, carea, cx - dx, cy - dy)) return;
                    RefreshAfterChange();
                });
            }

            foreach (var posn in _progress.Positions)
            {
                if (posn.Area != Storage.Gear && posn.Area != Storage.Pack) continue;
                var item = _progress.Inventory.Find(i => i.Id == posn.Id);
                if (item == null) continue;
                var pos = Cell(posn.Area, posn.X + (item.Width - 1) * 0.5f, posn.Y + (item.Height - 1) * 0.5f);
                var size = new Vector2(item.Width * step - 6f, item.Height * step - 6f);
                var tile = CreateImage(_diceRoot, "DockItem_" + item.Id, pos, size);
                tile.sprite = LoadSprite("gear_" + BaseIconKey(item.Id));
                tile.preserveAspect = true;
                tile.color = Color.white;
                if (!unlocked) continue;

                if (item.IsConsumable)
                {
                    string itemId = item.Id;
                    string itemName = item.NameZh;
                    Bind(tile, EventTriggerType.PointerClick, _ =>
                    {
                        if (moving != null) return;
                        if (_progress.UseConsumable(itemId))
                        {
                            if (_combat != null && _combat.Player != null)
                            {
                                _combat.Player.Hp = _progress.Hp;
                                _combat.Player.MissingLimbs = _progress.MissingLimbs;
                            }
                            Toast("已使用【" + itemName + "】");
                            RefreshStatus();
                            RefreshAfterChange();
                        }
                    });
                }

                ItemPosition captured = posn;
                Bind(tile, EventTriggerType.BeginDrag, e =>
                {
                    if (moving != null) return;
                    moving = captured;
                    dragged = tile;
                    origin = pos;
                    offset = Local((PointerEventData)e) - pos;
                    dx = Mathf.Clamp(Mathf.FloorToInt((offset.x + size.x / 2f) / step), 0, item.Width - 1);
                    dy = Mathf.Clamp(Mathf.FloorToInt((size.y / 2f - offset.y) / step), 0, item.Height - 1);
                    tile.raycastTarget = false;
                    tile.transform.SetAsLastSibling();
                });
                Bind(tile, EventTriggerType.Drag, e =>
                {
                    if (dragged == tile) tile.rectTransform.anchoredPosition = Local((PointerEventData)e) - offset;
                });
                Bind(tile, EventTriggerType.EndDrag, _ =>
                {
                    if (dragged != tile) return;
                    tile.rectTransform.anchoredPosition = origin;
                    tile.raycastTarget = true;
                    moving = null;
                    dragged = null;
                });
            }
        }

    }
}
