using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace Mumei
{
    public partial class GameBootstrap
    {
        void DrawBattleInventory(Transform parent) => DrawInventory(parent,true);

        void DrawInventory(Transform parent, bool battle)
        {
            _progress.ArrangeInventory();
            bool unlocked = !battle || _combat.Phase == CombatPhase.PlayerRoll;
            float step = battle ? 43 : 42;
            float top = battle ? -68 : 72;
            float left = battle ? -319 : -260;
            float right = left + 6 * step + 30;
            string role = _progress.HasJob ? (_progress.Job.Id == "warden" ? "守衛" : "藥師") : "新兵";
            int weapons = _progress.Positions.FindAll(p => p.Area == Storage.Gear && p.Id != _progress.Job?.Id).Count;
            CreateText(parent,"GearTitle",18,TextAnchor.MiddleCenter,new Vector2(left+2.5f*step,top+39),new Vector2(260,32),
                $"裝備　·　{role}　武器 {weapons}/{_progress.WeaponCapacity}");
            CreateText(parent,"PackTitle",18,TextAnchor.MiddleLeft,new Vector2(right+18,top+39),new Vector2(76,32),"行囊");
            var hint = CreateText(parent,"PackHint",16,TextAnchor.MiddleCenter,new Vector2(right+7*step,top+39),new Vector2(500,32),
                unlocked ? "拖曳整理　·　守衛可裝兩把武器" : "擲骰後鎖定　·　下回合可調整");
            ItemPosition moving = null;
            Image dragged = null;
            Vector2 origin = default, offset = default;
            int dx = 0, dy = 0;
            Vector2 Local(PointerEventData data)
            {
                RectTransformUtility.ScreenPointToLocalPointInRectangle((RectTransform)parent,data.position,data.pressEventCamera,out var point);
                return point;
            }
            void Bind(Image image, EventTriggerType type, UnityEngine.Events.UnityAction<BaseEventData> callback)
            {
                var trigger = image.GetComponent<EventTrigger>() ?? image.gameObject.AddComponent<EventTrigger>();
                var entry = new EventTrigger.Entry { eventID = type };
                entry.callback.AddListener(callback);
                trigger.triggers.Add(entry);
            }
            void Target(Image image, Storage area, int x, int y)
            {
                Bind(image,EventTriggerType.Drop,_ =>
                {
                    if (moving == null) return;
                    if (!_progress.MoveItem(moving.Id,area,x-dx,y-dy))
                    {
                        hint.text = "無法放置　·　請檢查空間、類型及武器上限";
                        return;
                    }
                    if (!battle) { ShowBag(); return; }
                    foreach (Transform child in _playerImg.transform) child.gameObject.SetActive(false);
                    ClearTemp(_playerImg.transform);
                    Dress(_playerImg,_progress);
                    _heldWeapon = null;
                    _heldShield = null;
                    foreach (var piece in _playerImg.GetComponentsInChildren<Image>())
                    {
                        if (piece.name.StartsWith("held_")) _heldWeapon = piece;
                        if (piece.name == "worn_round_shield") _heldShield = piece;
                    }
                    RefreshCombatView();
                    BuildDiceButtons();
                });
            }
            Vector2 Cell(Storage area, float x, float y) => new Vector2((area == Storage.Pack ? right : left)+x*step,top-y*step);
            foreach (var area in new[] { Storage.Gear, Storage.Pack })
                for (int y = 0; y < PlayerProgress.Rows; y++)
                    for (int x = 0; x < PlayerProgress.Columns(area); x++)
                    {
                        if (!PlayerProgress.IsCell(area,x,y)) continue;
                        var cell = CreateImage(parent,$"{area}_{x}_{y}",Cell(area,x,y),Vector2.one*step);
                        cell.color = new Color(.55f,.41f,.22f);
                        var inset = CreateImage(cell.transform,"Inset",Vector2.zero,Vector2.one*(step-2));
                        inset.color = new Color(.105f,.085f,.075f);
                        inset.raycastTarget = false;
                        Target(cell,area,x,y);
                    }
            Vector2 Wear(Storage area)
            {
                int n = (int)area - (int)Storage.Helmet;
                return battle ? new Vector2(-487,-66-76*n) : new Vector2(-112+260*n,214);
            }
            var slotSize = new Vector2(158,62);
            foreach (var area in new[] { Storage.Helmet, Storage.Armor, Storage.Shield })
            {
                var slot = CreateImage(parent,area.ToString(),Wear(area),slotSize);
                Frame(slot,"slate");
                CreateText(slot.transform,"Slot",17,TextAnchor.MiddleCenter,Vector2.zero,slotSize,
                    area == Storage.Helmet ? "頭盔" : area == Storage.Armor ? "護甲" : "盾牌").raycastTarget = false;
                Target(slot,area,0,0);
            }
            foreach (var p in _progress.Positions)
            {
                var item = _progress.Inventory.Find(i => i.Id == p.Id);
                bool grid = p.Area == Storage.Gear || p.Area == Storage.Pack;
                var pos = grid ? Cell(p.Area,p.X+(item.Width-1)*.5f,p.Y+(item.Height-1)*.5f) : Wear(p.Area);
                var size = grid ? new Vector2(item.Width*step-4,item.Height*step-4) : slotSize;
                var tile = CreateImage(parent,"Item_"+item.Id,pos,size);
                Frame(tile,item.IsJob ? "wine" : item.IsWeapon ? "brass" : "slate");
                bool wide = size.x > size.y*1.5f;
                float iconSize = wide ? size.y-6 : size.y-23;
                var icon = CreateImage(tile.transform,"Insignia",wide ? new Vector2((iconSize-size.x)*.5f+4,0) : new Vector2(0,8),Vector2.one*iconSize);
                icon.sprite = LoadSprite("gear_"+(item.Id=="starter_japanese" ? "wooden_blade" : item.Id));
                icon.preserveAspect = true;
                icon.raycastTarget = false;
                var label = CreateText(tile.transform,"Name",15,TextAnchor.MiddleCenter,
                    wide ? new Vector2(iconSize*.5f,0) : new Vector2(0,10-size.y*.5f),
                    new Vector2(wide ? size.x-iconSize-5 : size.x,20),item.NameZh);
                label.resizeTextForBestFit = true;
                label.resizeTextMaxSize = 15;
                label.resizeTextMinSize = 9;
                label.raycastTarget = false;
                Bind(tile,EventTriggerType.PointerEnter,_ =>
                {
                    if (moving == null && unlocked) hint.text = item.NameZh+"　·　"+item.DescriptionZh;
                });
                if (!unlocked) continue;
                Bind(tile,EventTriggerType.BeginDrag,e =>
                {
                    if (moving != null) return;
                    moving = p;
                    dragged = tile;
                    origin = pos;
                    offset = Local((PointerEventData)e)-pos;
                    dx = grid ? Mathf.Clamp(Mathf.FloorToInt((offset.x+size.x/2)/step),0,item.Width-1) : 0;
                    dy = grid ? Mathf.Clamp(Mathf.FloorToInt((size.y/2-offset.y)/step),0,item.Height-1) : 0;
                    tile.raycastTarget = false;
                    tile.transform.SetAsLastSibling();
                });
                Bind(tile,EventTriggerType.Drag,e =>
                {
                    if (dragged == tile) tile.rectTransform.anchoredPosition = Local((PointerEventData)e)-offset;
                });
                Bind(tile,EventTriggerType.EndDrag,_ =>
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
