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

        void ShowBag() => BuildMapBag(true);

        bool FirstKitAvailable => _phase == GamePhase.Map && _progress.CurrentAct == 1 &&
            _map != null && _map.Day > 0 && !_map.FirstKitClaimed;

        void ClaimFirstKit()
        {
            if (!FirstKitAvailable) return;
            foreach (var item in new[] { EquipmentItem.WoodenBlade(), EquipmentItem.RoundShield(), EquipmentItem.TravelerBoots() })
                _progress.AddToPack(item);
            _map.FirstKitClaimed = true;
            var notice = _mapRoot.Find("KitNotice");
            if (notice) Destroy(notice.gameObject);
            SaveMapCheckpoint();
            Toast("已收下逃亡者遺物　·　拖入裝備欄即可使用");
        }

        static string ItemHint(EquipmentItem item) =>
            $"{item.NameZh}　{item.Width} × {item.Height}　" +
            (item.IsWeapon ? (item.TwoHanded ? "雙手" : "單手") : "") +
            $"\n{item.DescriptionZh}\n{item.DiceDescription}";

        void BuildMapBag(bool reveal)
        {
            if (_mapRoot.Find("MapBagPopup") != null) return;
            var shade = CreateImage(_mapRoot, "MapBagPopup", Vector2.zero, new Vector2(1280, 720));
            shade.color = new Color(.02f, .03f, .06f, .58f);
            shade.raycastTarget = true;
            var panel = CreateImage(shade.transform, "BagPanel", Vector2.zero, new Vector2(1210, 540));
            panel.sprite = LoadUiSprite("ui_card_panel");
            panel.type = Image.Type.Sliced;
            CreateText(panel.transform,"Title",28,TextAnchor.MiddleLeft,new Vector2(-411,212),new Vector2(300,46),"裝備與行囊").color = GoldText;
            StatusImage(panel.transform,"Rule",new Vector2(0,174),new Vector2(1118,2),"ui_status_white",GoldText);
            foreach (int x in new[] {-558,0,558})
                StatusImage(panel.transform,"Stud",new Vector2(x,174),Vector2.one*14,"ui_status_diamond",Color.white);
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
            close.image.rectTransform.anchoredPosition = new Vector2(539, 212);
            DrawInventory(panel.transform, false);
            if (FirstKitAvailable)
            {
                var claim = CreateButton(panel.transform,"領取遺物",new Vector2(-190,212),new Vector2(162,44),() =>
                {
                    ClaimFirstKit();
                    shade.transform.SetParent(null,false);
                    shade.gameObject.SetActive(false);
                    Destroy(shade.gameObject);
                    BuildMapBag(false);
                });
                StyleParchmentButton(claim);
            }
            StyleExpedition(panel.transform);
            if (reveal) RevealPopup(panel, shade);
        }

        void DrawInventory(Transform parent, bool battle)
        {
            _progress.ArrangeInventory();
            bool unlocked = !battle || (!animating && _combat.Phase == CombatPhase.PlayerRoll);
            bool dock = parent == _diceRoot;
            float step = dock ? 40 : battle ? 46 : 60;
            float top = dock ? -185 : 75;
            float left = dock ? -164 - (_progress.Columns(Storage.Gear) - 1) * step : -step * 5;
            float right = dock ? 164 : step;
            if (dock)
            {
                var panel = CreateImage(parent, "WarTable", new Vector2(0,-237), new Vector2(254,158));
                Plate(panel, Surface.Glass);
                panel.raycastTarget = false;
                void Status(string key, int y, string text)
                {
                    var line = CreateText(panel.transform, key, 17, TextAnchor.MiddleCenter,
                        new Vector2(0,y), new Vector2(238,30), text);
                    line.color = GoldText;
                    line.raycastTarget = false;
                }
                Status("DiceCount", 51, $"行動骰  ×  {_progress.DiceCount}");
                Status("Preparation", -48, unlocked ? "拖放換裝　·　使用道具" : "裝備與道具已鎖定");
                if (animating) Status("Resolving", 0, "行動結算中");
            }
            foreach (var area in new[] { Storage.Gear, Storage.Pack })
            {
                int columns = _progress.Columns(area);
                float center = (area == Storage.Gear ? left : right) + (columns - 1) * step / 2;
                string title = area == Storage.Gear ? "裝備" : "行囊";
                if (dock)
                {
                    var tray = CreateImage(parent, title + "Tray", new Vector2(center,top-46), new Vector2(columns*step+24,214));
                    Plate(tray, Surface.Glass);
                    tray.raycastTarget = false;
                }
                var heading = CreateText(parent, title, 16, TextAnchor.MiddleCenter,
                    new Vector2(center, top + step / 2 + 14), new Vector2(columns * step, 26),
                    $"{title}　{columns} × 4");
                heading.color = GoldText;
                heading.raycastTarget = false;
            }
            if (!battle)
            {
                CreateText(parent,"Loadout",19,TextAnchor.MiddleRight,new Vector2(143,212),new Vector2(690,36),
                    $"{_progress.HeroNameZh}　 /　生命 {_progress.Hp}/{_progress.MaxHp}　·　骰子 {_progress.DiceCount}　·　金 {_progress.Gold}").color = StatusCream;
                int pending = _progress.Inventory.FindAll(i => i.Id != "fist" && !_progress.Positions.Exists(p => p.Id == i.Id)).Count;
                CreateText(parent,"PackHint",16,TextAnchor.MiddleCenter,new Vector2(0,-205),new Vector2(1060,38),
                    pending > 0 ? $"行囊空間不足 · {pending} 件待收納，騰出位置後自動放入" :
                    "拖放換裝　·　單手武器可雙持或配盾　·　雙手武器獨佔雙手").color = StatusCream;
            }
            var detail = CreateImage(parent,"GearPreview",Vector2.zero,new Vector2(312,108));
            detail.color = new Color(.055f,.065f,.085f,.98f);
            detail.raycastTarget = false;
            var hint = CreateText(detail.transform,"Description",15,TextAnchor.MiddleLeft,Vector2.zero,new Vector2(288,98),"");
            hint.color = StatusCream;
            hint.raycastTarget = false;
            hint.resizeTextForBestFit = true;
            hint.resizeTextMinSize = 12;
            hint.resizeTextMaxSize = 15;
            detail.gameObject.SetActive(false);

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
                    BuildMapBag(false);
                    return;
                }
                _combat.SyncPlayerEquipment();
                RefreshCombatView();
                if (dock) BuildDiceButtons();
                else OpenBattleBagOverlay(false);
            }
            void Target(Image image, Storage area, int x, int y)
            {
                Bind(image, EventTriggerType.Drop, _ =>
                {
                    if (moving == null) return;
                    if (!_progress.MoveItem(moving.Id, area, x - dx, y - dy))
                    {
                        Toast("無法放置　·　請檢查空間及雙手佔用");
                        return;
                    }

                    RefreshAfterChange();
                });
            }

            Image medicineTarget = null;
            void SetupMedicineTarget()
            {
                if (dock && unlocked && _progress.Inventory.Exists(i => i.IsConsumable))
                {
                    medicineTarget = CreateImage(parent, "MedicineTarget", PlayerSpot + Vector2.up * 160, new Vector2(192,320));
                    medicineTarget.color = new Color(.18f,.84f,.62f,.18f);
                    medicineTarget.raycastTarget = true;
                    var prompt = CreateText(medicineTarget.transform, "UseHint", 18, TextAnchor.MiddleCenter,
                        new Vector2(0,-135), new Vector2(190,36), "放開以使用藥物");
                    prompt.raycastTarget = false;
                    Bind(medicineTarget, EventTriggerType.Drop, e =>
                    {
                        if (moving == null || !dragged || ((PointerEventData)e).pointerDrag != dragged.gameObject ||
                            animating || _combat.Phase != CombatPhase.PlayerRoll) return;
                        var medicine = _progress.Inventory.Find(i => i.Id == moving.Id && i.IsConsumable);
                        if (medicine == null || !_progress.UseConsumable(medicine.Id)) return;
                        _combat.Player.Hp = _progress.Hp;
                        _combat.Player.MissingLimbs = _progress.MissingLimbs;
                        Toast("已使用【" + medicine.NameZh + "】");
                        RefreshStatus();
                        RefreshAfterChange();
                    });
                    medicineTarget.gameObject.SetActive(false);
                }
            }
            SetupMedicineTarget();

            Vector2 Cell(Storage area, float x, float y) => new Vector2((area == Storage.Pack ? right : left) + x * step, top - y * step);
            foreach (var area in new[] { Storage.Gear, Storage.Pack })
                for (int y = 0; y < PlayerProgress.Rows; y++)
                    for (int x = 0; x < _progress.Columns(area); x++)
                    {
                        var cell = CreateImage(parent, $"{area}_{x}_{y}", Cell(area, x, y), Vector2.one * (step - 1));
                        if (!battle)
                        {
                            cell.rectTransform.sizeDelta = Vector2.one * (step - 2);
                            cell.sprite = LoadUiSprite("ui_card_panel");
                            cell.type = Image.Type.Sliced;
                            cell.pixelsPerUnitMultiplier = 3;
                            var inset = CreateImage(cell.transform,"Inset",Vector2.zero,Vector2.one*(step-9));
                            inset.raycastTarget = false;
                            inset.color = area == Storage.Gear ? new Color(.14f,.24f,.29f) : new Color(.09f,.16f,.22f);
                        }
                        else
                        {
                            cell.color = dock ? (area == Storage.Gear ? new Color(.21f,.32f,.34f,.9f) : new Color(.19f,.22f,.28f,.9f)) :
                                area == Storage.Gear ? new Color(.16f,.34f,.43f) : new Color(.09f,.20f,.32f);
                        }
                        Target(cell, area, x, y);
                    }

            foreach (var p in _progress.Positions)
            {
                var item = _progress.Inventory.Find(i => i.Id == p.Id);
                if (item == null) continue;
                var pos = Cell(p.Area, p.X + (item.Width - 1) * .5f, p.Y + (item.Height - 1) * .5f);
                var size = new Vector2(item.Width * step - 4, item.Height * step - 4);
                var tile = CreateImage(parent, "Item_" + item.Id, pos, size);
                tile.color = new Color(.19f,.16f,.15f);
                var icon = CreateImage(tile.transform, "Insignia", Vector2.zero, size - Vector2.one * 4);
                icon.sprite = LoadSprite("gear_" + BaseIconKey(item.TypeId));
                icon.preserveAspect = true;
                icon.raycastTarget = false;
                if (!icon.sprite)
                {
                    icon.enabled = false;
                    CreateText(tile.transform,"Name",12,TextAnchor.MiddleCenter,Vector2.zero,size,item.NameZh).raycastTarget = false;
                }

                Bind(tile, EventTriggerType.PointerEnter, _ =>
                {
                    if (moving != null) return;
                    tile.color = new Color(.45f,.33f,.13f);
                    detail.rectTransform.anchoredPosition = dock
                        ? new Vector2(pos.x, top + step / 2 + 102)
                        : new Vector2(pos.x + (pos.x < 0 ? 1 : -1) * (size.x / 2 + 164), Mathf.Max(pos.y, -260));
                    hint.text = ItemHint(item);
                    if (battle && item.IsConsumable)
                        hint.text = hint.text.Replace("點擊使用", unlocked ? "拖到主角使用" : "下回合可用");
                    detail.transform.SetAsLastSibling();
                    detail.gameObject.SetActive(true);
                });
                Bind(tile, EventTriggerType.PointerExit, _ =>
                {
                    tile.color = new Color(.19f,.16f,.15f);
                    detail.gameObject.SetActive(false);
                });
                if (!unlocked) continue;

                if (!battle && item.IsConsumable)
                {
                    string itemId = item.Id;
                    string itemName = item.NameZh;
                    Bind(tile, EventTriggerType.PointerClick, _ =>
                    {
                        if (moving != null) return;
                        if (_progress.UseConsumable(itemId))
                        {
                            Toast("已使用【" + itemName + "】");
                            RefreshStatus();
                            RefreshAfterChange();
                        }
                    });
                }

                Bind(tile, EventTriggerType.BeginDrag, e =>
                {
                    if (moving != null) return;
                    detail.gameObject.SetActive(false);
                    moving = p;
                    if (medicineTarget && item.IsConsumable) medicineTarget.gameObject.SetActive(true);
                    dragged = tile;
                    origin = pos;
                    offset = Local((PointerEventData)e) - pos;
                    dx = Mathf.Clamp(Mathf.FloorToInt((offset.x + size.x / 2) / step), 0, item.Width - 1);
                    dy = Mathf.Clamp(Mathf.FloorToInt((size.y / 2 - offset.y) / step), 0, item.Height - 1);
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
                    if (medicineTarget) medicineTarget.gameObject.SetActive(false);
                    tile.rectTransform.anchoredPosition = origin;
                    tile.raycastTarget = true;
                    moving = null;
                    dragged = null;
                });
            }
        }

        void DrawBattleDockInventory() => DrawInventory(_diceRoot, true);
    }
}
