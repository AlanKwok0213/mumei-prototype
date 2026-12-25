using System.Collections.Generic;

namespace Mumei
{
    public enum Storage { Pack, Gear, Helmet, Armor, Shield }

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
            if (item.Id == Weapon?.Id || item.Id == SecondWeapon?.Id || item.Id == Job?.Id) return Storage.Gear;
            if (item.Id == Helmet?.Id) return Storage.Helmet;
            if (item.Id == Armor?.Id) return Storage.Armor;
            if (item.Id == Shield?.Id) return Storage.Shield;
            return Storage.Pack;
        }

        bool Fits(EquipmentItem item, Storage area, int x, int y)
        {
            if (area != Storage.Pack && area != Storage.Gear)
                return !Positions.Exists(p => p.Area == area && p.Id != item.Id);
            if (!IsCell(area,x,y) || !IsCell(area,x+item.Width-1,y+item.Height-1) ||
                !IsCell(area,x+item.Width-1,y) || !IsCell(area,x,y+item.Height-1)) return false;
            foreach (var p in Positions)
            {
                if (p.Area != area || p.Id == item.Id) continue;
                var other = Inventory.Find(i => i.Id == p.Id);
                if (x < p.X + other.Width && p.X < x + item.Width &&
                    y < p.Y + other.Height && p.Y < y + item.Height) return false;
            }
            return true;
        }

        // Old saves only stored equipped IDs. Reserve valid placements before packing new loot.
        public void ArrangeInventory()
        {
            foreach (var item in new[] { Weapon, SecondWeapon, Job, Shield, Helmet, Armor })
                if (!string.IsNullOrEmpty(item?.Id) && item.Id != "fist" && !Inventory.Exists(i => i.Id == item.Id))
                    Inventory.Add(item);
            var saved = Positions;
            Positions = new List<ItemPosition>();
            if (saved != null)
                foreach (var p in saved)
                {
                    var item = Inventory.Find(i => i.Id == p.Id);
                    if (item != null && AreaFor(item) == p.Area && !Positions.Exists(q => q.Id == p.Id) &&
                        Fits(item,p.Area,p.X,p.Y)) Positions.Add(p);
                }
            foreach (var item in Inventory)
            {
                if (Positions.Exists(p => p.Id == item.Id)) continue;
                var area = AreaFor(item);
                for (int n = 0; n < Rows * Columns(area); n++)
                {
                    int x = n % Columns(area), y = n / Columns(area);
                    if (!Fits(item,area,x,y)) continue;
                    Positions.Add(new ItemPosition { Id = item.Id, Area = area, X = x, Y = y });
                    break;
                }
            }
        }

        public bool MoveItem(string id, Storage area, int x, int y)
        {
            var item = Inventory.Find(i => i.Id == id);
            var from = Positions.Find(p => p.Id == id);
            if (item == null || from == null || !Fits(item,area,x,y)) return false;
            if (area == Storage.Gear && !(item.IsWeapon || item.IsJob) ||
                area == Storage.Helmet && !item.IsHelmet || area == Storage.Armor && !item.IsArmor ||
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
