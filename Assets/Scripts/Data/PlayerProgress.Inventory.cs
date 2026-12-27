using System.Collections.Generic;

namespace Mumei
{
    public enum Storage { Pack, Gear, Helmet, Armor, Shield, Underclothes, Boots }

    [System.Serializable]
    public class ItemPosition
    {
        public string Id;
        public Storage Area;
        public int X, Y;
    }

    public partial class PlayerProgress
    {
        public List<ItemPosition> Positions = new List<ItemPosition>();
        public const int Rows = 5;
        public static int Columns(Storage area) => area == Storage.Pack ? 14 : 6;

        public static bool IsCell(Storage area, int x, int y)
        {
            int width = Columns(area);
            return x >= 0 && y >= 0 && x < width && y < Rows &&
                !(x == 0 && y == Rows - 1) && !(y == 0 && x >= width - (area == Storage.Pack ? 2 : 1));
        }

        Storage AreaFor(EquipmentItem item)
        {
            if (item.IsConsumable) return Storage.Pack;
            if (item.Id == Weapon?.Id || item.Id == SecondWeapon?.Id || item.Id == Job?.Id) return Storage.Gear;
            if (item.Id == Helmet?.Id) return Storage.Helmet;
            if (item.Id == Armor?.Id) return Storage.Armor;
            if (item.Id == Shield?.Id) return Storage.Shield;
            if (item.Id == Underclothes?.Id) return Storage.Underclothes;
            if (item.Id == Boots?.Id) return Storage.Boots;
            return Storage.Pack;
        }

        public bool Fits(EquipmentItem item, Storage area, int x, int y)
        {
            if (area != Storage.Pack && area != Storage.Gear)
                return !Positions.Exists(p => p.Area == area && p.Id != item.Id);
            if (!IsCell(area, x, y) || !IsCell(area, x + item.Width - 1, y + item.Height - 1) ||
                !IsCell(area, x + item.Width - 1, y) || !IsCell(area, x, y + item.Height - 1)) return false;
            foreach (var p in Positions)
            {
                if (p.Area != area || p.Id == item.Id) continue;
                var other = Inventory.Find(i => i.Id == p.Id);
                if (other == null) continue;
                if (x < p.X + other.Width && p.X < x + item.Width &&
                    y < p.Y + other.Height && p.Y < y + item.Height) return false;
            }
            return true;
        }

        public void ArrangeInventory()
        {
            void Add(EquipmentItem item)
            {
                if (item != null && item.Id != "fist" && !Inventory.Exists(i => i.Id == item.Id))
                    Inventory.Add(item);
            }
            Add(Weapon); Add(SecondWeapon); Add(Job); Add(Helmet); Add(Armor); Add(Shield); Add(Underclothes); Add(Boots);
            Positions.RemoveAll(p => !Inventory.Exists(i => i.Id == p.Id) ||
                p.Area != AreaFor(Inventory.Find(i => i.Id == p.Id)));
            foreach (var item in Inventory)
            {
                if (item.Id == "fist") continue;
                if (Positions.Exists(p => p.Id == item.Id)) continue;
                var area = AreaFor(item);
                if (area != Storage.Pack && area != Storage.Gear)
                {
                    if (Fits(item, area, 0, 0))
                        Positions.Add(new ItemPosition { Id = item.Id, Area = area, X = 0, Y = 0 });
                    continue;
                }
                bool placed = false;
                for (int y = 0; y < Rows && !placed; y++)
                for (int x = 0; x < Columns(area) && !placed; x++)
                {
                    if (!Fits(item, area, x, y)) continue;
                    Positions.Add(new ItemPosition { Id = item.Id, Area = area, X = x, Y = y });
                    placed = true;
                }
            }
        }

        public bool MoveItem(string id, Storage area, int x, int y)
        {
            var item = Inventory.Find(i => i.Id == id);
            var from = Positions.Find(p => p.Id == id);
            if (item == null || from == null || !Fits(item, area, x, y)) return false;
            if (item.IsConsumable && area != Storage.Pack) return false;
            if (area == Storage.Gear && !(item.IsWeapon || item.IsJob) ||
                area == Storage.Helmet && !item.IsHelmet ||
                area == Storage.Armor && !item.IsArmor ||
                area == Storage.Underclothes && !item.IsUnderclothes ||
                area == Storage.Boots && !item.IsBoots ||
                area == Storage.Shield && (!item.IsShield || SecondWeapon?.IsWeapon == true)) return false;
            if (from.Area != area)
            {
                if (area == Storage.Pack)
                {
                    if (item.IsJob)
                    {
                        if (SecondWeapon?.IsWeapon == true) return false;
                        Job = null;
                    }
                    if (item.Id == Weapon?.Id)
                    {
                        Weapon = SecondWeapon?.IsWeapon == true ? SecondWeapon : EquipmentItem.Fist();
                        SecondWeapon = null;
                    }
                    if (item.Id == SecondWeapon?.Id) SecondWeapon = null;
                    if (item.IsHelmet) Helmet = null;
                    if (item.IsArmor) Armor = null;
                    if (item.IsUnderclothes) Underclothes = null;
                    if (item.IsBoots) Boots = null;
                    if (item.IsShield) Shield = null;
                }
                else
                {
                    if (item.IsJob && HasJob || item.IsWeapon && Weapon?.IsWeapon == true &&
                        Weapon.Id != "fist" && (WeaponCapacity == 1 || SecondWeapon?.IsWeapon == true || Shield?.IsShield == true)) return false;
                    Equip(item);
                }
            }
            from.Area = area;
            from.X = x;
            from.Y = y;
            return true;
        }
    }
}
