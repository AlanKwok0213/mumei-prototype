using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;
using UnityEngine.U2D.Animation;

namespace Mumei
{
    public enum RigAnimState
    {
        Idle,
        Move,
        Punch,
        Attack,
        Heavy,
        Block,
        Hit,
        Sever_Disarm,
        Defeat
    }

    public struct PaperDollLoadout
    {
        public Color SkinTint;
        public int Hair;
        public int Beard;
        public int Scar;
        public bool ShadowMask;
        public string UnderclothesKey; // "", "tunic", "merchant"
        public string ArmorKey;        // "", "mail", "bandit", "hero"
        public string HelmetKey;       // "", "hood", "helm", "bandit", "hero"
        public string BootsKey;        // "", "boots"
        public string WeaponRKey;      // "", "wooden_blade", "starter_club", "starter_staff", "long_blade", "meibing_katana", "bandit_blade", "hero_greatsword"
        public string OffhandKey;      // "", "shield_round", or weapon key
        public bool OffhandIsShield;
        public string ClassPropKey;    // "", "medic", "warden"
        public int MissingLimbs;

        public bool Missing(BodyPart part) => (MissingLimbs & (1 << (int)part)) != 0;
    }

    /// <summary>
    /// Shared 2D skeletal humanoid paper-doll rig powered by Unity 2D Animation
    /// (SpriteLibrary + SpriteLibraryAsset + SpriteResolver) with hand-painted
    /// Unicorn Overlord / Vanillaware joint-split sprites and seamless overlaps.
    /// </summary>
    public partial class HumanoidPaperDollRig : MonoBehaviour
    {
        public static readonly Color[] SkinTones =
        {
            new Color(0.92f, 0.86f, 0.80f, 1f), // Pale prisoner
            new Color(1.00f, 1.00f, 1.00f, 1f), // Natural hand-painted default
            new Color(0.88f, 0.78f, 0.68f, 1f), // Sun-tanned
            new Color(0.74f, 0.62f, 0.52f, 1f)  // Deep bronze
        };

        static SpriteLibraryAsset _sharedLib;
        static readonly Dictionary<string, Sprite> _cache = new Dictionary<string, Sprite>();

        public RectTransform Root { get; private set; }
        SpriteLibrary _library;

        // Skeletal bone hierarchy (canonical 280x360 frame, grounded at y = 0)
        RectTransform _pelvis, _torso, _head;
        RectTransform _armRU, _armRL, _armLU, _armLL;
        RectTransform _legRU, _legRL, _legLU, _legLL;
        RectTransform _weaponRSocket, _offhandLSocket;

        // Sprite layers bound to bones
        Image _imgHead, _imgHair, _imgBeard, _imgScar, _imgShadowMask, _imgHelmet;
        Image _imgTorso, _imgTorsoUnder, _imgTorsoArmor, _imgClassProp;
        Image _imgArmRU, _imgArmRUUnder, _imgArmRUArmor;
        Image _imgArmRL, _imgArmRLUnder, _imgArmRLArmor;
        Image _imgArmLU, _imgArmLUUnder, _imgArmLUArmor;
        Image _imgArmLL, _imgArmLLUnder, _imgArmLLArmor;
        Image _imgLegRU, _imgLegRUUnder, _imgLegRUArmor;
        Image _imgLegRL, _imgLegRLUnder, _imgLegRLArmor, _imgBootsR;
        Image _imgLegLU, _imgLegLUUnder, _imgLegLUArmor;
        Image _imgLegLL, _imgLegLLUnder, _imgLegLLArmor, _imgBootsL;
        Image _imgWeaponR, _imgOffhandL;

        // SpriteResolvers for 2D Animation compliance
        SpriteResolver _resTorsoArmor, _resHelmet, _resWeaponR, _resOffhandL;

        public bool IsCombatStance;
        public bool StaticPreview;
        PaperDollLoadout _loadout;
        RigAnimState _animState = RigAnimState.Idle;
        float _animTime;
        float _oneShotDuration;
        bool _isOneShot;

        public static SpriteLibraryAsset SharedLibrary
        {
            get
            {
                if (_sharedLib != null) return _sharedLib;
                _sharedLib = ScriptableObject.CreateInstance<SpriteLibraryAsset>();
                _sharedLib.name = "MumeiHumanoidSpriteLibrary";
                RegisterCategory("Base", new[]
                {
                    "base_Head", "base_Torso",
                    "base_ArmR_Upper", "base_ArmR_Lower", "base_ArmR_Severed",
                    "base_ArmL_Upper", "base_ArmL_Lower", "base_ArmL_Severed",
                    "base_LegR_Upper", "base_LegR_Lower", "base_LegR_Severed",
                    "base_LegL_Upper", "base_LegL_Lower", "base_LegL_Severed"
                });
                RegisterCategory("HeadFeat", new[]
                {
                    "head_shadow_mask",
                    "hair_1", "hair_2", "hair_3",
                    "beard_1", "beard_2", "beard_3",
                    "scar_1", "scar_2", "scar_3"
                });
                var gearSets = new[] { "tunic", "mail", "bandit", "hero", "merchant" };
                var gearParts = new[] { "Torso", "ArmR_Upper", "ArmR_Lower", "ArmL_Upper", "ArmL_Lower", "LegR_Upper", "LegR_Lower", "LegL_Upper", "LegL_Lower" };
                var allGear = new List<string>();
                foreach (var g in gearSets)
                    foreach (var p in gearParts)
                        allGear.Add(g + "_" + p);
                RegisterCategory("Armor", allGear.ToArray());
                RegisterCategory("Helmet", new[] { "hood_Head", "helm_Head", "bandit_Head", "hero_Head" });
                RegisterCategory("Boots", new[] { "boots_LegR_Lower", "boots_LegL_Lower" });
                RegisterCategory("Weapon", new[]
                {
                    "wpn_wooden_blade", "wpn_starter_club", "wpn_starter_staff",
                    "wpn_long_blade", "wpn_meibing_katana", "wpn_bandit_blade", "wpn_hero_greatsword"
                });
                RegisterCategory("Shield", new[] { "shield_round" });
                RegisterCategory("Prop", new[] { "prop_medic", "prop_warden" });
                return _sharedLib;
            }
        }

        static void RegisterCategory(string category, string[] keys)
        {
            foreach (var k in keys)
            {
                var sp = LoadPartSprite(k);
                if (sp != null) _sharedLib.AddCategoryLabel(sp, category, k);
            }
        }

        public static Sprite LoadPartSprite(string key)
        {
            if (string.IsNullOrEmpty(key)) return null;
            if (_cache.TryGetValue(key, out var cached) && cached != null) return cached;
            var sp = Resources.Load<Sprite>("Sprites/PaperDoll/" + key);
            if (sp == null)
            {
                var tex = Resources.Load<Texture2D>("Sprites/PaperDoll/" + key);
                if (tex != null)
                {
                    sp = Sprite.Create(tex, new Rect(0, 0, tex.width, tex.height), new Vector2(0.5f, 0.5f), 100f);
                    sp.name = key;
                }
            }
            if (sp != null) _cache[key] = sp;
            return sp;
        }

        public static HumanoidPaperDollRig Create(Transform parent, string name, Vector2 anchoredPos, float scale = 1f)
        {
            var go = new GameObject(name, typeof(RectTransform));
            go.transform.SetParent(parent, false);
            var rig = go.AddComponent<HumanoidPaperDollRig>();
            rig.BuildSkeleton();
            rig.Root.anchoredPosition = anchoredPos;
            rig.Root.localScale = Vector3.one * scale;
            return rig;
        }

        void BuildSkeleton()
        {
            Root = GetComponent<RectTransform>();
            Root.sizeDelta = new Vector2(280, 360);
            Root.pivot = new Vector2(0.5f, 0f); // Grounded feet at y = 0!

            _library = gameObject.AddComponent<SpriteLibrary>();
            _library.spriteLibraryAsset = SharedLibrary;

            // Pelvis anchored to bottom-center (0.5, 0) at y = 152 (canonical pelvis y = 198 on 350 foot line -> 350 - 198 = 152!)
            _pelvis = MakeBone(Root, "Pelvis", new Vector2(0, 152), new Vector2(0.5f, 0.5f));
            _pelvis.anchorMin = _pelvis.anchorMax = new Vector2(0.5f, 0f);

            // 1. Back Leg (Left, viewer-right) — tucked cleanly behind Torso skirt/loincloth
            _legLU = MakeBone(_pelvis, "LegL_Upper", new Vector2(18, -2), new Vector2(0.5f, 0.5f));
            _imgLegLU = MakeLayer(_legLU, "Base", new Vector2(4, -37), new Vector2(108, 130));
            _imgLegLUUnder = MakeLayer(_legLU, "Under", new Vector2(4, -37), new Vector2(108, 130));
            _imgLegLUArmor = MakeLayer(_legLU, "Armor", new Vector2(4, -37), new Vector2(108, 130));

            _legLL = MakeBone(_legLU, "LegL_Lower", new Vector2(10, -66), new Vector2(0.5f, 0.5f));
            _imgLegLL = MakeLayer(_legLL, "Base", new Vector2(7, -42), new Vector2(118, 128));
            _imgLegLLUnder = MakeLayer(_legLL, "Under", new Vector2(7, -42), new Vector2(118, 128));
            _imgLegLLArmor = MakeLayer(_legLL, "Armor", new Vector2(7, -42), new Vector2(118, 128));
            _imgBootsL = MakeLayer(_legLL, "Boots", new Vector2(7, -42), new Vector2(118, 128));

            // 2. Back Arm (Left, viewer-right) + Offhand Socket
            _armLU = MakeBone(_pelvis, "ArmL_Upper", new Vector2(32, 96), new Vector2(0.5f, 0.5f));
            _imgArmLU = MakeLayer(_armLU, "Base", new Vector2(10, -32), new Vector2(104, 116));
            _imgArmLUUnder = MakeLayer(_armLU, "Under", new Vector2(10, -32), new Vector2(104, 116));
            _imgArmLUArmor = MakeLayer(_armLU, "Armor", new Vector2(10, -32), new Vector2(104, 116));

            _armLL = MakeBone(_armLU, "ArmL_Lower", new Vector2(10, -52), new Vector2(0.5f, 0.5f));
            _imgArmLL = MakeLayer(_armLL, "Base", new Vector2(4, -42), new Vector2(104, 128));
            _imgArmLLUnder = MakeLayer(_armLL, "Under", new Vector2(4, -42), new Vector2(104, 128));
            _imgArmLLArmor = MakeLayer(_armLL, "Armor", new Vector2(4, -42), new Vector2(104, 128));

            _offhandLSocket = MakeBone(_armLL, "OffhandL_Socket", new Vector2(6, -24), new Vector2(0.5f, 0.5f));
            _imgOffhandL = MakeLayer(_offhandLSocket, "OffhandL", Vector2.zero, new Vector2(96, 140));
            _resOffhandL = _offhandLSocket.gameObject.AddComponent<SpriteResolver>();

            // 3. Front Leg (Right, viewer-left) — tucked cleanly behind Torso skirt/loincloth
            _legRU = MakeBone(_pelvis, "LegR_Upper", new Vector2(-20, -2), new Vector2(0.5f, 0.5f));
            _imgLegRU = MakeLayer(_legRU, "Base", new Vector2(-4, -37), new Vector2(108, 130));
            _imgLegRUUnder = MakeLayer(_legRU, "Under", new Vector2(-4, -37), new Vector2(108, 130));
            _imgLegRUArmor = MakeLayer(_legRU, "Armor", new Vector2(-4, -37), new Vector2(108, 130));

            _legRL = MakeBone(_legRU, "LegR_Lower", new Vector2(-8, -66), new Vector2(0.5f, 0.5f));
            _imgLegRL = MakeLayer(_legRL, "Base", new Vector2(3, -42), new Vector2(118, 128));
            _imgLegRLUnder = MakeLayer(_legRL, "Under", new Vector2(3, -42), new Vector2(118, 128));
            _imgLegRLArmor = MakeLayer(_legRL, "Armor", new Vector2(3, -42), new Vector2(118, 128));
            _imgBootsR = MakeLayer(_legRL, "Boots", new Vector2(3, -42), new Vector2(118, 128));

            // 4. Torso + Head (overlaps hips & thighs cleanly so bending never shows a seam!)
            _torso = MakeBone(_pelvis, "Torso", Vector2.zero, new Vector2(0.5f, 0.5f));
            _imgTorso = MakeLayer(_torso, "Base", new Vector2(0, 53), new Vector2(160, 190));
            _imgTorsoUnder = MakeLayer(_torso, "Under", new Vector2(0, 53), new Vector2(160, 190));
            _imgTorsoArmor = MakeLayer(_torso, "Armor", new Vector2(0, 53), new Vector2(160, 190));
            _resTorsoArmor = _imgTorsoArmor.gameObject.AddComponent<SpriteResolver>();
            _imgClassProp = MakeLayer(_torso, "ClassProp", new Vector2(-22, 12), new Vector2(34, 34));

            _head = MakeBone(_torso, "Head", new Vector2(4, 120), new Vector2(0.5f, 0.5f));
            _imgHead = MakeLayer(_head, "Base", new Vector2(0, 36), new Vector2(120, 120));
            _imgScar = MakeLayer(_head, "Scar", new Vector2(0, 36), new Vector2(120, 120));
            _imgBeard = MakeLayer(_head, "Beard", new Vector2(0, 36), new Vector2(120, 120));
            _imgHair = MakeLayer(_head, "Hair", new Vector2(0, 36), new Vector2(120, 120));
            _imgShadowMask = MakeLayer(_head, "ShadowMask", new Vector2(0, 36), new Vector2(120, 120));
            _imgHelmet = MakeLayer(_head, "Helmet", new Vector2(0, 36), new Vector2(120, 120));
            _resHelmet = _imgHelmet.gameObject.AddComponent<SpriteResolver>();

            // 5. Front Arm (Right, viewer-left) — parented to _torso so shoulder moves seamlessly with torso!
            _armRU = MakeBone(_torso, "ArmR_Upper", new Vector2(-38, 98), new Vector2(0.5f, 0.5f));
            _imgArmRU = MakeLayer(_armRU, "Base", new Vector2(-10, -32), new Vector2(104, 116));
            _imgArmRUUnder = MakeLayer(_armRU, "Under", new Vector2(-10, -32), new Vector2(104, 116));
            _imgArmRUArmor = MakeLayer(_armRU, "Armor", new Vector2(-10, -32), new Vector2(104, 116));

            _armRL = MakeBone(_armRU, "ArmR_Lower", new Vector2(-12, -52), new Vector2(0.5f, 0.5f));
            _weaponRSocket = MakeBone(_armRL, "WeaponR_Socket", new Vector2(-2, -46), new Vector2(0.5f, 0.22f));
            _imgWeaponR = MakeLayer(_weaponRSocket, "WeaponR", new Vector2(0, 56), new Vector2(80, 220));
            _resWeaponR = _weaponRSocket.gameObject.AddComponent<SpriteResolver>();

            _imgArmRL = MakeLayer(_armRL, "Base", new Vector2(-4, -42), new Vector2(104, 128));
            _imgArmRLUnder = MakeLayer(_armRL, "Under", new Vector2(-4, -42), new Vector2(104, 128));
            _imgArmRLArmor = MakeLayer(_armRL, "Armor", new Vector2(-4, -42), new Vector2(104, 128));
        }

        static RectTransform MakeBone(Transform parent, string name, Vector2 pos, Vector2 pivot)
        {
            var go = new GameObject(name, typeof(RectTransform));
            go.transform.SetParent(parent, false);
            var rt = go.GetComponent<RectTransform>();
            rt.pivot = pivot;
            rt.anchoredPosition = pos;
            rt.sizeDelta = Vector2.zero;
            return rt;
        }

        static Image MakeLayer(Transform parent, string name, Vector2 pos, Vector2 size)
        {
            var go = new GameObject(name, typeof(RectTransform), typeof(Image));
            go.transform.SetParent(parent, false);
            var img = go.GetComponent<Image>();
            img.rectTransform.anchoredPosition = pos;
            img.rectTransform.sizeDelta = size;
            img.preserveAspect = true;
            img.raycastTarget = false;
            img.enabled = false;
            return img;
        }

        void SetLayer(Image img, string category, string key, Color tint)
        {
            if (img == null) return;
            if (string.IsNullOrEmpty(key))
            {
                img.enabled = false;
                return;
            }
            var sp = _library != null ? _library.GetSprite(category, key) : null;
            if (sp == null) sp = LoadPartSprite(key);
            img.sprite = sp;
            img.color = tint;
            img.enabled = sp != null;
        }

        static void TryResolve(SpriteResolver resolver, string category, string key)
        {
            if (resolver == null || string.IsNullOrEmpty(key)) return;
            try { resolver.SetCategoryAndLabel(category, key); } catch { }
        }

        public static string MapWeaponKey(EquipmentItem item)
        {
            if (item == null || !item.IsWeapon || item.Id == "fist") return "";
            switch (item.Id)
            {
                case "starter_japanese":
                case "wooden_blade": return "wooden_blade";
                case "starter_european": return "starter_club";
                case "starter_chinese": return "starter_staff";
                case "long_blade": return "long_blade";
                case "meibing_katana": return "meibing_katana";
                case "bandit_blade": return "bandit_blade";
                case "hero_greatsword": return "hero_greatsword";
                default: return "wooden_blade";
            }
        }

        public static string MapHelmetKey(EquipmentItem item, string preset)
        {
            if (item == null || !item.IsHelmet) return "";
            if (item.Id == "hero_helm") return "hero";
            if (item.Id == "peasant_hood") return preset == "bandit" ? "bandit" : "hood";
            return "helm";
        }

        public static string MapArmorKey(EquipmentItem item, string preset)
        {
            if (item == null || !item.IsArmor) return "";
            if (item.Id == "hero_armor") return "hero";
            return "mail";
        }

        public static string MapUnderclothesKey(EquipmentItem item, string preset)
        {
            if (item == null || !item.IsUnderclothes) return "";
            if (preset == "merchant") return "merchant";
            if (preset == "bandit") return "bandit";
            return "tunic";
        }

        float bodyWidth = 1f;

        public void SetBodyBuild(int build)
        {
            bodyWidth = build switch { 1 => .86f, 2 => 1.12f, 3 => 1.23f, _ => 1f };
            var scale = Root.localScale;
            scale.x = Mathf.Sign(scale.x) * scale.y * bodyWidth;
            Root.localScale = scale;
        }

        public void ApplyPlayer(PlayerProgress p)
        {
            if (p == null) return;
            SetBodyBuild(p.BodyBuild);
            int skinIdx = Mathf.Clamp(p.Skin, 0, SkinTones.Length - 1);
            var lo = new PaperDollLoadout
            {
                SkinTint = SkinTones[skinIdx],
                Hair = p.Hair,
                Beard = p.Beard,
                Scar = p.Scar,
                ShadowMask = p.ShadowMask,
                UnderclothesKey = MapUnderclothesKey(p.Underclothes, "prisoner"),
                ArmorKey = MapArmorKey(p.Armor, "prisoner"),
                HelmetKey = MapHelmetKey(p.Helmet, "prisoner"),
                BootsKey = p.Boots != null && p.Boots.IsBoots ? "boots" : "",
                WeaponRKey = p.HasWeapon ? MapWeaponKey(p.Weapon) : "",
                OffhandIsShield = p.HasShield,
                OffhandKey = p.HasShield ? "shield_round" : (p.HasSecondWeapon ? MapWeaponKey(p.SecondWeapon) : ""),
                ClassPropKey = p.HasJob ? p.Job.Id : "",
                MissingLimbs = p.MissingLimbs
            };
            ApplyLoadout(lo);
        }

        public void ApplyEnemy(FighterActor e)
        {
            if (e == null) return;
            string preset = string.IsNullOrEmpty(e.RigPreset) ? "bandit" : e.RigPreset;
            var lo = new PaperDollLoadout
            {
                SkinTint = preset == "hero" ? SkinTones[0] : preset == "merchant" ? SkinTones[2] : SkinTones[1],
                Hair = preset == "merchant" ? 2 : 1,
                Beard = preset == "merchant" ? 2 : preset == "bandit" ? 1 : 0,
                Scar = preset == "bandit" ? 1 : 0,
                ShadowMask = preset == "boss" || preset == "sentinel" || preset == "bandit",
                UnderclothesKey = MapUnderclothesKey(e.EquipUnderclothes, preset),
                ArmorKey = MapArmorKey(e.EquipArmor, preset),
                HelmetKey = MapHelmetKey(e.EquipHelmet, preset),
                BootsKey = e.EquipBoots != null ? "boots" : "",
                WeaponRKey = e.HasActiveWeapon ? MapWeaponKey(e.EquipWeapon) : "",
                OffhandIsShield = e.HasActiveShield,
                OffhandKey = e.HasActiveShield ? "shield_round" : "",
                ClassPropKey = "",
                MissingLimbs = e.MissingLimbs
            };
            ApplyLoadout(lo);
        }

        public void ApplyLoadout(PaperDollLoadout lo)
        {
            _loadout = lo;
            Color skin = lo.SkinTint.a > 0.01f ? lo.SkinTint : Color.white;
            Color white = Color.white;

            bool sevR = lo.Missing(BodyPart.RightArm);
            bool sevL = lo.Missing(BodyPart.LeftArm);
            bool missingRightLeg = lo.Missing(BodyPart.RightLeg);
            bool sevLeg = lo.Missing(BodyPart.LeftLeg);

            bool hasBodyCover = !string.IsNullOrEmpty(lo.UnderclothesKey) || !string.IsNullOrEmpty(lo.ArmorKey);
            bool hasFootCover = hasBodyCover || !string.IsNullOrEmpty(lo.BootsKey);

            // Base body parts (hide bare prisoner shackles whenever covered by tunic/armor/boots; always show severed stumps/peg!)
            SetLayer(_imgTorso, "Base", hasBodyCover ? "" : "base_Torso", skin);
            SetLayer(_imgArmRU, "Base", hasBodyCover ? "" : "base_ArmR_Upper", skin);
            SetLayer(_imgArmRL, "Base", sevR ? "base_ArmR_Severed" : (hasBodyCover ? "" : "base_ArmR_Lower"), sevR ? white : skin);
            SetLayer(_imgArmLU, "Base", hasBodyCover ? "" : "base_ArmL_Upper", skin);
            SetLayer(_imgArmLL, "Base", sevL ? "base_ArmL_Severed" : (hasBodyCover ? "" : "base_ArmL_Lower"), sevL ? white : skin);
            SetLayer(_imgLegRU, "Base", hasBodyCover ? "" : "base_LegR_Upper", skin);
            SetLayer(_imgLegRL, "Base", missingRightLeg ? "" : hasFootCover ? "" : "base_LegR_Lower", skin);
            SetLayer(_imgLegLU, "Base", hasBodyCover ? "" : "base_LegL_Upper", skin);
            SetLayer(_imgLegLL, "Base", sevLeg ? "base_LegL_Severed" : (hasFootCover ? "" : "base_LegL_Lower"), sevLeg ? white : skin);

            // Head appearance (independent of shared body skeleton)
            if (lo.ShadowMask)
            {
                _imgHead.enabled = false;
                _imgHair.enabled = false;
                _imgBeard.enabled = false;
                _imgScar.enabled = false;
                SetLayer(_imgShadowMask, "HeadFeat", "head_shadow_mask", white);
            }
            else
            {
                _imgShadowMask.enabled = false;
                string headChoice = lo.Hair > 0 ? "hair_" + Mathf.Clamp(lo.Hair, 1, 3) : "base_Head";
                SetLayer(_imgHead, lo.Hair > 0 ? "HeadFeat" : "Base", headChoice, skin);
                _imgHair.enabled = false;
                _imgBeard.enabled = false;
                _imgScar.enabled = false;
            }

            // Underclothes layer
            string u = lo.UnderclothesKey;
            SetLayer(_imgTorsoUnder, "Armor", string.IsNullOrEmpty(u) ? "" : u + "_Torso", white);
            SetLayer(_imgArmRUUnder, "Armor", string.IsNullOrEmpty(u) ? "" : u + "_ArmR_Upper", white);
            SetLayer(_imgArmRLUnder, "Armor", string.IsNullOrEmpty(u) || sevR ? "" : u + "_ArmR_Lower", white);
            SetLayer(_imgArmLUUnder, "Armor", string.IsNullOrEmpty(u) ? "" : u + "_ArmL_Upper", white);
            SetLayer(_imgArmLLUnder, "Armor", string.IsNullOrEmpty(u) || sevL ? "" : u + "_ArmL_Lower", white);
            SetLayer(_imgLegRUUnder, "Armor", string.IsNullOrEmpty(u) ? "" : u + "_LegR_Upper", white);
            SetLayer(_imgLegRLUnder, "Armor", missingRightLeg ? "" : string.IsNullOrEmpty(u) ? "" : u + "_LegR_Lower", white);
            SetLayer(_imgLegLUUnder, "Armor", string.IsNullOrEmpty(u) ? "" : u + "_LegL_Upper", white);
            SetLayer(_imgLegLLUnder, "Armor", string.IsNullOrEmpty(u) || sevLeg ? "" : u + "_LegL_Lower", white);

            // Armor layer
            string a = lo.ArmorKey;
            SetLayer(_imgTorsoArmor, "Armor", string.IsNullOrEmpty(a) ? "" : a + "_Torso", white);
            TryResolve(_resTorsoArmor, "Armor", string.IsNullOrEmpty(a) ? "" : a + "_Torso");
            SetLayer(_imgArmRUArmor, "Armor", string.IsNullOrEmpty(a) ? "" : a + "_ArmR_Upper", white);
            SetLayer(_imgArmRLArmor, "Armor", string.IsNullOrEmpty(a) || sevR ? "" : a + "_ArmR_Lower", white);
            SetLayer(_imgArmLUArmor, "Armor", string.IsNullOrEmpty(a) ? "" : a + "_ArmL_Upper", white);
            SetLayer(_imgArmLLArmor, "Armor", string.IsNullOrEmpty(a) || sevL ? "" : a + "_ArmL_Lower", white);
            SetLayer(_imgLegRUArmor, "Armor", string.IsNullOrEmpty(a) ? "" : a + "_LegR_Upper", white);
            SetLayer(_imgLegRLArmor, "Armor", missingRightLeg ? "" : string.IsNullOrEmpty(a) ? "" : a + "_LegR_Lower", white);
            SetLayer(_imgLegLUArmor, "Armor", string.IsNullOrEmpty(a) ? "" : a + "_LegL_Upper", white);
            SetLayer(_imgLegLLArmor, "Armor", string.IsNullOrEmpty(a) || sevLeg ? "" : a + "_LegL_Lower", white);

            // Helmet (naturally covers head/mask when equipped)
            string hKey = string.IsNullOrEmpty(lo.HelmetKey) ? "" : lo.HelmetKey + "_Head";
            SetLayer(_imgHelmet, "Helmet", hKey, white);
            TryResolve(_resHelmet, "Helmet", hKey);

            // Boots (hidden on severed leg!)
            SetLayer(_imgBootsR, "Boots", missingRightLeg ? "" : string.IsNullOrEmpty(lo.BootsKey) ? "" : "boots_LegR_Lower", white);
            SetLayer(_imgBootsL, "Boots", string.IsNullOrEmpty(lo.BootsKey) || sevLeg ? "" : "boots_LegL_Lower", white);

            // Right-hand Weapon (hidden when unarmed or right arm severed)
            string wKey = (!sevR && !string.IsNullOrEmpty(lo.WeaponRKey)) ? "wpn_" + lo.WeaponRKey : "";
            SetLayer(_imgWeaponR, "Weapon", wKey, white);
            TryResolve(_resWeaponR, "Weapon", wKey);

            // Offhand Shield or Dual Weapon (hidden when left arm severed)
            if (!sevL && !string.IsNullOrEmpty(lo.OffhandKey))
            {
                if (lo.OffhandIsShield)
                {
                    _imgOffhandL.rectTransform.sizeDelta = new Vector2(96, 140);
                    SetLayer(_imgOffhandL, "Shield", lo.OffhandKey, white);
                    TryResolve(_resOffhandL, "Shield", lo.OffhandKey);
                }
                else
                {
                    _imgOffhandL.rectTransform.sizeDelta = new Vector2(68, 190);
                    SetLayer(_imgOffhandL, "Weapon", "wpn_" + lo.OffhandKey, white);
                    TryResolve(_resOffhandL, "Weapon", "wpn_" + lo.OffhandKey);
                }
            }
            else
            {
                _imgOffhandL.enabled = false;
            }

            // Class Prop
            SetLayer(_imgClassProp, "Prop", string.IsNullOrEmpty(lo.ClassPropKey) ? "" : "prop_" + lo.ClassPropKey, white);
        }


        Image _painted;
        public bool PaintedCombatActive => _painted != null && _painted.enabled;

        public void SetPaintedCombat(string key)
        {
            if (string.IsNullOrEmpty(key))
            {
                if (_painted != null) _painted.enabled = false;
                return;
            }
            if (_painted == null)
            {
                var go = new GameObject("PaintedCombat", typeof(RectTransform), typeof(CanvasRenderer), typeof(Image));
                go.transform.SetParent(Root, false);
                _painted = go.GetComponent<Image>();
                _painted.raycastTarget = false;
                _painted.preserveAspect = true;
                var rt = _painted.rectTransform;
                rt.anchorMin = rt.anchorMax = new Vector2(0.5f, 0f);
                rt.pivot = new Vector2(0.5f, 0f);
                rt.anchoredPosition = Vector2.zero;
            }
            var sp = LoadPartSprite(key);
            _painted.sprite = sp;
            _painted.enabled = sp != null;
            _painted.color = Color.white;
            if (sp != null)
            {
                float h = 332f;
                float w = h * (sp.rect.width / Mathf.Max(1f, sp.rect.height));
                _painted.rectTransform.sizeDelta = new Vector2(w, h);
            }
            _painted.transform.SetAsLastSibling();
            if (_painted.enabled) HidePaperDollLayers();
        }

        readonly System.Collections.Generic.List<Image> _paintOverlays = new System.Collections.Generic.List<Image>();

        bool IsPaintOverlay(Image img)
        {
            for (int i = 0; i < _paintOverlays.Count; i++)
                if (_paintOverlays[i] == img) return true;
            return false;
        }

        /// <summary>Stack ink outfit/feature layers that share the painted sprite canvas.</summary>
        public void SetPaintedOverlays(string[] keys)
        {
            if (_painted == null) return;
            int need = keys == null ? 0 : keys.Length;
            while (_paintOverlays.Count < need)
            {
                var go = new GameObject("PaintOverlay" + _paintOverlays.Count, typeof(RectTransform), typeof(CanvasRenderer), typeof(Image));
                go.transform.SetParent(_painted.transform, false);
                var img = go.GetComponent<Image>();
                img.raycastTarget = false;
                img.preserveAspect = false;
                var rt = img.rectTransform;
                rt.anchorMin = Vector2.zero;
                rt.anchorMax = Vector2.one;
                rt.offsetMin = Vector2.zero;
                rt.offsetMax = Vector2.zero;
                _paintOverlays.Add(img);
            }
            for (int i = 0; i < _paintOverlays.Count; i++)
            {
                var img = _paintOverlays[i];
                if (img == null) continue;
                if (i < need && !string.IsNullOrEmpty(keys[i]))
                {
                    var sp = LoadPartSprite(keys[i]);
                    img.sprite = sp;
                    img.enabled = sp != null && _painted.enabled;
                    img.color = Color.white;
                    img.transform.SetAsLastSibling();
                }
                else img.enabled = false;
            }
        }

        void HidePaperDollLayers()
        {
            var images = Root.GetComponentsInChildren<Image>(true);
            for (int i = 0; i < images.Length; i++)
            {
                if (images[i] == _painted) continue;
                if (IsPaintOverlay(images[i])) continue;
                images[i].enabled = false;
            }
        }

        void LateUpdate()
        {
            if (_uoDoll)
            {
                HideLegacyBattleLayers();
                ApplyUoPose();
                return;
            }
            if (_painted == null || !_painted.enabled || Root == null) return;
            HidePaperDollLayers();
            float breath = StaticPreview ? 0f : Mathf.Sin(Time.time * 2.4f) * 2.6f;
            _painted.rectTransform.anchoredPosition = new Vector2(0f, breath);
            float counter = Root.localScale.x < 0f ? -1f : 1f;
            _painted.rectTransform.localScale = new Vector3(counter, 1f, 1f);
        }

        public void SetFacing(Facing facing, float baseScale = 1f)
        {
            if (Root == null) return;
            float sign = facing == Facing.Right ? 1f : -1f;
            Root.localScale = new Vector3(sign * baseScale * bodyWidth, baseScale, 1f);
        }

        public void PlayAnim(RigAnimState state, float duration = 0.45f)
        {
            _animState = state;
            _animTime = 0f;
            _isOneShot = state != RigAnimState.Idle && state != RigAnimState.Defeat;
            _oneShotDuration = Mathf.Max(0.15f, duration);
        }

        void Update()
        {
            if (_pelvis == null) return;
            _animTime += Time.deltaTime;
            if (_isOneShot && _animTime >= _oneShotDuration)
            {
                _animState = RigAnimState.Idle;
                _animTime = 0f;
                _isOneShot = false;
            }
            EvaluatePose();
        }

        void EvaluatePose()
        {
            float t = _animTime;
            float p = _isOneShot ? Mathf.Clamp01(t / _oneShotDuration) : 0f;

            // Canonical resting angles = 0 so the hand-painted artwork assembles seamlessly!
            float pelvisY = 152f;
            float torsoZ = 0f;
            float headZ = 0f;
            float armRUZ = 0f, armRLZ = 0f;
            float armLUZ = 0f, armLLZ = 0f;
            float legRUZ = 0f, legRLZ = 0f;
            float legLUZ = 0f, legLLZ = 0f;
            float weaponZ = -30f;
            float offhandZ = 0f;

            // TRUE Unicorn Overlord x Darkest Dungeon Combat Stance:
            // Deep bent-knee lunge, low pelvis, forward torso lean, HIGH raised fists / forward weapon / upright chest shield!
            if (IsCombatStance && !_uoDoll)
            {
                bool unarmed = string.IsNullOrEmpty(_loadout.WeaponRKey);
                bool hasShield = _loadout.OffhandIsShield && !string.IsNullOrEmpty(_loadout.OffhandKey);
                pelvisY = 128f;
                torsoZ = -16f;
                headZ = 13f;
                // Seamless bent-knee combat lunge (clear bent front knee & braced back leg with zero sprite seam)
                legLUZ = 34f; legLLZ = -44f;
                legRUZ = -26f; legRLZ = -14f;
                if (unarmed)
                {
                    // High boxer/brawler guard: BOTH elbows bent sharply upward -> lead & rear fists raised to CHEST/CHIN level!
                    if (!_loadout.Missing(BodyPart.RightArm)) { armRUZ = 34f; armRLZ = 104f; }
                    if (!_loadout.Missing(BodyPart.LeftArm))
                    {
                        if (hasShield) { armLUZ = 44f; armLLZ = 46f; offhandZ = -84f; }
                        else { armLUZ = 54f; armLLZ = 88f; }
                    }
                }
                else
                {
                    // Armed combat guard: weapon arm raised & blade angled aggressively FORWARD; shield held UP guarding chest!
                    if (!_loadout.Missing(BodyPart.RightArm)) { armRUZ = 30f; armRLZ = 72f; weaponZ = -68f; }
                    if (!_loadout.Missing(BodyPart.LeftArm))
                    {
                        if (hasShield) { armLUZ = 44f; armLLZ = 44f; offhandZ = -84f; }
                        else { armLUZ = 38f; armLLZ = 72f; }
                    }
                }
            }

            switch (_animState)
            {
                case RigAnimState.Idle:
                {
                    float breath = Mathf.Sin(t * (IsCombatStance ? 3.0f : 2.4f));
                    pelvisY += breath * (IsCombatStance ? 2.4f : 1.8f);
                    torsoZ += breath * 1.2f;
                    headZ -= breath * 1.0f;
                    armRUZ += breath * 2.2f;
                    armLUZ -= breath * 2.0f;
                    break;
                }
                case RigAnimState.Move:
                {
                    float stride = Mathf.Sin(p * Mathf.PI * 2f);
                    pelvisY += Mathf.Abs(stride) * 4.5f;
                    torsoZ = -4f;
                    legRUZ = stride * 14f;
                    legLUZ = -stride * 14f;
                    armRUZ = -stride * 12f;
                    armLUZ = stride * 12f;
                    break;
                }
                case RigAnimState.Punch:
                {
                    float swing = Mathf.Sin(p * Mathf.PI);
                    torsoZ = -10f * swing;
                    if (!_loadout.Missing(BodyPart.RightArm))
                    {
                        armRUZ = Mathf.Lerp(-8f, 64f, swing);
                        armRLZ = Mathf.Lerp(20f, 4f, swing);
                    }
                    else
                    {
                        armLUZ = Mathf.Lerp(6f, 68f, swing);
                        armLLZ = Mathf.Lerp(18f, 4f, swing);
                    }
                    break;
                }
                case RigAnimState.Attack:
                {
                    float swing = Mathf.Sin(p * Mathf.PI);
                    torsoZ = Mathf.Lerp(4f, -12f, swing);
                    armRUZ = Mathf.Lerp(-26f, 58f, swing);
                    armRLZ = Mathf.Lerp(24f, -10f, swing);
                    weaponZ = Mathf.Lerp(-12f, -72f, swing);
                    break;
                }
                case RigAnimState.Heavy:
                {
                    float wind = p < 0.4f ? p / 0.4f : 1f - (p - 0.4f) / 0.6f;
                    float slam = p < 0.4f ? 0f : (p - 0.4f) / 0.6f;
                    pelvisY += wind * 6f - slam * 5f;
                    torsoZ = Mathf.Lerp(10f, -16f, slam);
                    armRUZ = Mathf.Lerp(-48f, 72f, slam);
                    armRLZ = Mathf.Lerp(32f, -14f, slam);
                    weaponZ = Mathf.Lerp(6f, -86f, slam);
                    break;
                }
                case RigAnimState.Block:
                {
                    float hold = Mathf.Sin(p * Mathf.PI);
                    torsoZ = 5f * hold;
                    armLUZ = Mathf.Lerp(0f, 34f, hold);
                    armLLZ = Mathf.Lerp(0f, 26f, hold);
                    armRUZ = Mathf.Lerp(0f, 12f, hold);
                    break;
                }
                case RigAnimState.Hit:
                {
                    float recoil = Mathf.Sin(p * Mathf.PI);
                    pelvisY -= recoil * 4f;
                    torsoZ = 12f * recoil;
                    headZ = 10f * recoil;
                    armRUZ = -18f * recoil;
                    armLUZ = -14f * recoil;
                    break;
                }
                case RigAnimState.Sever_Disarm:
                {
                    float recoil = Mathf.Sin(p * Mathf.PI);
                    pelvisY -= recoil * 5f;
                    torsoZ = 16f * recoil;
                    headZ = 12f * recoil;
                    armRUZ = -26f * recoil;
                    armLUZ = -18f * recoil;
                    break;
                }
                case RigAnimState.Defeat:
                {
                    float fall = Mathf.Clamp01(t / 0.45f);
                    pelvisY = Mathf.Lerp(152f, 46f, fall);
                    torsoZ = Mathf.Lerp(0f, 78f, fall);
                    legRUZ = Mathf.Lerp(0f, 64f, fall);
                    legLUZ = Mathf.Lerp(0f, 70f, fall);
                    break;
                }
            }

            _pelvis.anchoredPosition = new Vector2(0, pelvisY);
            _torso.localRotation = Quaternion.Euler(0, 0, torsoZ);
            _head.localRotation = Quaternion.Euler(0, 0, headZ);
            _armRU.localRotation = Quaternion.Euler(0, 0, armRUZ);
            _armRL.localRotation = Quaternion.Euler(0, 0, armRLZ);
            // Keep back shoulder (_armLU) locked to the forward-leaning torso while preserving behind-torso draw order!
            float rad = torsoZ * Mathf.Deg2Rad;
            float cs = Mathf.Cos(rad), sn = Mathf.Sin(rad);
            _armLU.anchoredPosition = new Vector2(32f * cs - 96f * sn, 32f * sn + 96f * cs);
            _armLU.localRotation = Quaternion.Euler(0, 0, torsoZ + armLUZ);
            _armLL.localRotation = Quaternion.Euler(0, 0, armLLZ);
            _offhandLSocket.localRotation = Quaternion.Euler(0, 0, offhandZ);
            _legRU.localRotation = Quaternion.Euler(0, 0, legRUZ);
            _legRL.localRotation = Quaternion.Euler(0, 0, legRLZ);
            _legLU.localRotation = Quaternion.Euler(0, 0, legLUZ);
            _legLL.localRotation = Quaternion.Euler(0, 0, legLLZ);
            _weaponRSocket.localRotation = Quaternion.Euler(0, 0, weaponZ);
        }
    }
}
