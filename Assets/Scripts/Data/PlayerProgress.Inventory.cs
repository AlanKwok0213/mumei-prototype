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
        public bool WaistBag, BackPack;
        public const int Rows = 4;
        public int Columns(Storage area) => area == Storage.Pack ? (BackPack ? 6 : 5) : (WaistBag ? 5 : 4);

        Storage AreaFor(EquipmentItem item) =>
            item.Id == Weapon?.Id || item.Id == SecondWeapon?.Id || item.Id == Job?.Id ||
            item.Id == Helmet?.Id || item.Id == Armor?.Id || item.Id == Shield?.Id ||
            item.Id == Underclothes?.Id || item.Id == Boots?.Id ? Storage.Gear : Storage.Pack;

        bool CanWear(EquipmentItem item)
        {
            if (item.IsWeapon)
                return item.TwoHanded ? Weapon?.Id == "fist" && Shield == null :
                    Weapon?.Id == "fist" || (WeaponCapacity == 2 && SecondWeapon == null);
            if (item.IsShield) return Shield == null && SecondWeapon == null && Weapon?.TwoHanded != true;
            if (item.IsJob) return Job == null;
            if (item.IsHelmet) return Helmet == null;
            if (item.IsArmor) return Armor == null;
            if (item.IsBoots) return Boots == null;
            return item.IsUnderclothes && Underclothes == null;
        }

        public bool Fits(EquipmentItem item, Storage area, int x, int y)
        {
            if ((area != Storage.Pack && area != Storage.Gear) || x < 0 || y < 0 ||
                x + item.Width > Columns(area) || y + item.Height > Rows) return false;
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
            // Unity deserializes empty inline equipment slots as objects without IDs.
            Inventory.RemoveAll(item => item == null || string.IsNullOrEmpty(item.Id));
            if (string.IsNullOrEmpty(SecondWeapon?.Id)) SecondWeapon = null;
            if (string.IsNullOrEmpty(Job?.Id)) Job = null;
            if (string.IsNullOrEmpty(Helmet?.Id)) Helmet = null;
            if (string.IsNullOrEmpty(Armor?.Id)) Armor = null;
            if (string.IsNullOrEmpty(Shield?.Id)) Shield = null;
            if (string.IsNullOrEmpty(Underclothes?.Id)) Underclothes = null;
            if (string.IsNullOrEmpty(Boots?.Id)) Boots = null;
            void Add(EquipmentItem item)
            {
                if (!string.IsNullOrEmpty(item?.Id) && item.Id != "fist" && !Inventory.Exists(i => i.Id == item.Id))
                    Inventory.Add(item);
            }
            Add(Weapon); Add(SecondWeapon); Add(Job); Add(Helmet); Add(Armor); Add(Shield); Add(Underclothes); Add(Boots);
            if (Weapon?.TwoHanded == true) { SecondWeapon = null; Shield = null; }
            if (SecondWeapon?.TwoHanded == true || Shield != null) SecondWeapon = null;
            var previous = Positions;
            Positions = new List<ItemPosition>();
            foreach (var p in previous)
            {
                var stored = Inventory.Find(i => i.Id == p.Id);
                if (stored != null && stored.Id != "fist" && p.Area == AreaFor(stored) &&
                    !Positions.Exists(q => q.Id == p.Id) && Fits(stored, p.Area, p.X, p.Y)) Positions.Add(p);
            }
            // Repack obsolete save layouts, keeping valid player placements first.
            foreach (var item in Inventory)
            {
                if (item.Id == "fist") continue;
                if (Positions.Exists(p => p.Id == item.Id)) continue;
                var area = AreaFor(item);
                if (TryPlace(item, area)) continue;
                if (area == Storage.Gear)
                {
                    Unwear(item);
                    TryPlace(item, Storage.Pack);
                }
            }
        }

        bool TryPlace(EquipmentItem item, Storage area)
        {
            for (int y = 0; y < Rows; y++)
            for (int x = 0; x < Columns(area); x++)
            {
                if (!Fits(item, area, x, y)) continue;
                Positions.Add(new ItemPosition { Id = item.Id, Area = area, X = x, Y = y });
                return true;
            }
            return false;
        }

        void Unwear(EquipmentItem item)
        {
            if (item.IsJob) Job = null;
            if (item.Id == Weapon?.Id)
            {
                Weapon = SecondWeapon ?? EquipmentItem.Fist();
                SecondWeapon = null;
            }
            if (item.Id == SecondWeapon?.Id) SecondWeapon = null;
            if (item.IsHelmet) Helmet = null;
            if (item.IsArmor) Armor = null;
            if (item.IsUnderclothes) Underclothes = null;
            if (item.IsBoots) Boots = null;
            if (item.IsShield) Shield = null;
        }

        public bool MoveItem(string id, Storage area, int x, int y)
        {
            var item = Inventory.Find(i => i.Id == id);
            var from = Positions.Find(p => p.Id == id);
            if (item == null || from == null || !Fits(item, area, x, y)) return false;
            if (from.Area != area)
            {
                if (area == Storage.Pack) Unwear(item);
                else if (CanWear(item)) Wear(item);
                else return false;
            }
            from.Area = area;
            from.X = x;
            from.Y = y;
            return true;
        }
    }
}
