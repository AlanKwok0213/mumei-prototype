using UnityEngine;
using UnityEngine.UI;

namespace Mumei
{
    public partial class HumanoidPaperDollRig
    {
        bool _uoDoll;
        bool _uoEnemy;
        bool _uoSeveredLegs;
        RectTransform _uoRoot;
        RectTransform _uoPelvis, _uoTorso, _uoHead;
        RectTransform _uoArmBU, _uoArmBL, _uoArmFU, _uoArmFL;
        RectTransform _uoLegBU, _uoLegBL, _uoLegFU, _uoLegFL;
        readonly System.Collections.Generic.List<Image> _uoImages = new System.Collections.Generic.List<Image>();
        Image _uoLegBLImage, _uoLegFLImage, _uoStump;
        readonly System.Collections.Generic.List<Image> _uoShadowImages = new System.Collections.Generic.List<Image>();
        readonly System.Collections.Generic.List<Image> _uoShadowSources = new System.Collections.Generic.List<Image>();
        Material _uoShadowMat;
        RectTransform _uoShadowRoot;
        Image _uoGearArmorTorso, _uoGearArmorArmB, _uoGearArmorArmF;
        Image _uoGearBootsB, _uoGearBootsF, _uoGearShield, _uoGearWeapon;
        bool _uoGearArmor, _uoGearBoots, _uoGearShieldOn, _uoGearWeaponOn;

        struct Joint
        {
            public float x, y;
            public Joint(float x, float y) { this.x = x; this.y = y; }
        }

        public void EnableUoPaperDoll(bool enemy, bool severedLegs)
        {
            _uoEnemy = enemy;
            _uoSeveredLegs = severedLegs && !enemy;
            if (_painted != null) _painted.enabled = false;
            if (_uoRoot == null) BuildUoDoll();
            _uoDoll = true;
            _uoRoot.gameObject.SetActive(true);
            ApplySeveredVisual();
            ApplyUoGearVisual();
            HideLegacyBattleLayers();
            ApplyUoPose();
        }

        void HideLegacyBattleLayers()
        {
            if (Root == null) return;
            if (_painted != null) _painted.enabled = false;
            var images = Root.GetComponentsInChildren<Image>(true);
            for (int i = 0; i < images.Length; i++)
            {
                if (IsUoImage(images[i])) continue;
                images[i].enabled = false;
            }
        }

        bool IsUoImage(Image img)
        {
            for (int i = 0; i < _uoImages.Count; i++)
                if (_uoImages[i] == img) return true;
            return false;
        }

        void BuildUoDoll()
        {
            string prefix = _uoEnemy ? "uopd_enemy_" : "uopd_hero_";
            float canvasW = _uoEnemy ? 565f : 1085f;
            float canvasH = _uoEnemy ? 463f : 496f;
            float scale = 250f / canvasH;

            Joint pelvis, hipB, kneeB, hipF, kneeF, neck, shB, elB, shF, elF;
            if (_uoEnemy)
            {
                pelvis = new Joint(292, 236);
                hipF = new Joint(226, 248);
                kneeF = new Joint(198, 318);
                hipB = new Joint(352, 252);
                kneeB = new Joint(398, 338);
                neck = new Joint(256, 100);
                shF = new Joint(228, 118);
                elF = new Joint(198, 138);
                shB = new Joint(348, 118);
                elB = new Joint(356, 176);
            }
            else
            {
                pelvis = new Joint(548, 232);
                hipB = new Joint(520, 246);
                kneeB = new Joint(510, 332);
                hipF = new Joint(578, 248);
                kneeF = new Joint(612, 320);
                neck = new Joint(574, 106);
                shB = new Joint(524, 126);
                elB = new Joint(530, 188);
                shF = new Joint(604, 152);
                elF = new Joint(638, 180);
            }

            var rootGo = new GameObject("UoPaperDoll", typeof(RectTransform));
            rootGo.transform.SetParent(Root, false);
            _uoRoot = rootGo.GetComponent<RectTransform>();
            _uoRoot.anchorMin = _uoRoot.anchorMax = new Vector2(0.5f, 0f);
            _uoRoot.pivot = new Vector2(0.5f, 0f);
            _uoRoot.sizeDelta = new Vector2(canvasW * scale, canvasH * scale);
            _uoRoot.anchoredPosition = Vector2.zero;
            _uoRoot.localScale = Vector3.one;

            // Local space of _uoRoot: origin at top-center, +x right, +y up. Image y grows downward.
            Vector2 Local(Joint j) => new Vector2((j.x - canvasW * 0.5f) * scale, -j.y * scale);

            _uoPelvis = MakeUoBone(_uoRoot, "UoPelvis", Local(pelvis));

            _uoLegBL = null;
            _uoLegBU = MakeUoBone(_uoPelvis, "UoLegB_Upper", Local(hipB) - Local(pelvis));
            AddUoPart(_uoLegBU, prefix + "legB_upper", hipB, canvasW, canvasH, scale);
            _uoLegBL = MakeUoBone(_uoLegBU, "UoLegB_Lower", Local(kneeB) - Local(hipB));
            _uoLegBLImage = AddUoPart(_uoLegBL, prefix + "legB_lower", kneeB, canvasW, canvasH, scale);

            _uoLegFU = MakeUoBone(_uoPelvis, "UoLegF_Upper", Local(hipF) - Local(pelvis));
            AddUoPart(_uoLegFU, prefix + "legF_upper", hipF, canvasW, canvasH, scale);
            _uoLegFL = MakeUoBone(_uoLegFU, "UoLegF_Lower", Local(kneeF) - Local(hipF));
            _uoLegFLImage = AddUoPart(_uoLegFL, prefix + "legF_lower", kneeF, canvasW, canvasH, scale);

            _uoTorso = MakeUoBone(_uoPelvis, "UoTorso", Vector2.zero);
            AddUoPart(_uoTorso, prefix + "torso", pelvis, canvasW, canvasH, scale);

            _uoHead = MakeUoBone(_uoTorso, "UoHead", Local(neck) - Local(pelvis));
            AddUoPart(_uoHead, prefix + "head", neck, canvasW, canvasH, scale);

            _uoArmBU = MakeUoBone(_uoTorso, "UoArmB_Upper", Local(shB) - Local(pelvis));
            AddUoPart(_uoArmBU, prefix + "armB_upper", shB, canvasW, canvasH, scale);
            _uoArmBL = MakeUoBone(_uoArmBU, "UoArmB_Lower", Local(elB) - Local(shB));
            AddUoPart(_uoArmBL, prefix + "armB_lower", elB, canvasW, canvasH, scale);

            _uoArmFU = MakeUoBone(_uoTorso, "UoArmF_Upper", Local(shF) - Local(pelvis));
            AddUoPart(_uoArmFU, prefix + "armF_upper", shF, canvasW, canvasH, scale);
            _uoArmFL = MakeUoBone(_uoArmFU, "UoArmF_Lower", Local(elF) - Local(shF));
            AddUoPart(_uoArmFL, prefix + "armF_lower", elF, canvasW, canvasH, scale);

            BuildUoShadows(canvasH, scale);
            // Draw order: back limbs behind, then torso, head, arms in front.
            _uoLegBU.SetSiblingIndex(0);
            _uoLegFU.SetSiblingIndex(1);
            _uoTorso.SetSiblingIndex(2);
        }

        static RectTransform MakeUoBone(Transform parent, string name, Vector2 pos)
        {
            var go = new GameObject(name, typeof(RectTransform));
            go.transform.SetParent(parent, false);
            var rt = go.GetComponent<RectTransform>();
            rt.anchorMin = rt.anchorMax = new Vector2(0.5f, 1f);
            rt.pivot = new Vector2(0.5f, 0.5f);
            rt.anchoredPosition = pos;
            rt.sizeDelta = Vector2.zero;
            return rt;
        }

        Image AddUoPart(RectTransform bone, string key, Joint joint, float canvasW, float canvasH, float scale)
        {
            var go = new GameObject(key, typeof(RectTransform), typeof(CanvasRenderer), typeof(Image));
            go.transform.SetParent(bone, false);
            var img = go.GetComponent<Image>();
            img.raycastTarget = false;
            img.preserveAspect = false;
            var sp = LoadPartSprite(key);
            img.sprite = sp;
            img.enabled = sp != null;
            img.color = Color.white;
            var rt = img.rectTransform;
            rt.anchorMin = rt.anchorMax = new Vector2(0.5f, 0.5f);
            // Pivot at the joint. Unity pivot y is from the bottom of the sprite.
            rt.pivot = new Vector2(joint.x / canvasW, 1f - joint.y / canvasH);
            rt.sizeDelta = new Vector2(canvasW * scale, canvasH * scale);
            rt.anchoredPosition = Vector2.zero;
            _uoImages.Add(img);
            return img;
        }

        void ApplySeveredVisual()
        {
            if (_uoLegBLImage != null) _uoLegBLImage.enabled = _uoLegBLImage.sprite != null && !_uoSeveredLegs;
            if (_uoSeveredLegs && _uoStump == null && !_uoEnemy)
            {
                // Below-knee stump stays on the back thigh; the figure remains upright.
                var sp = LoadPartSprite("uopd_hero_stump");
                if (sp != null && _uoLegBU != null)
                {
                    var go = new GameObject("UoStump", typeof(RectTransform), typeof(CanvasRenderer), typeof(Image));
                    go.transform.SetParent(_uoLegBU, false);
                    _uoStump = go.GetComponent<Image>();
                    _uoStump.sprite = sp;
                    _uoStump.raycastTarget = false;
                    _uoStump.preserveAspect = false;
                    var rt = _uoStump.rectTransform;
                    rt.anchorMin = rt.anchorMax = new Vector2(0.5f, 0.5f);
                    rt.pivot = new Vector2(520f / 1085f, 1f - 246f / 496f);
                    float stumpScale = 250f / 496f;
                    rt.sizeDelta = new Vector2(1085f * stumpScale, 496f * stumpScale);
                    rt.anchoredPosition = Vector2.zero;
                    _uoImages.Add(_uoStump);
                }
            }
            if (_uoStump != null) _uoStump.enabled = _uoSeveredLegs && _uoStump.sprite != null;
        }

        void ApplyUoPose()
        {
            if (!_uoDoll || _uoPelvis == null) return;
            float counter = Root != null && Root.localScale.x < 0f ? -1f : 1f;
            _uoRoot.localScale = new Vector3(counter, 1f, 1f);

            float t = _animTime;
            float p = _isOneShot ? Mathf.Clamp01(t / Mathf.Max(0.15f, _oneShotDuration)) : 0f;
            float pelvisY = 0f;
            float torsoZ = 0f, headZ = 0f;
            float armBU = 0f, armBL = 0f, armFU = 0f, armFL = 0f;
            float legBU = 0f, legBL = 0f, legFU = 0f, legFL = 0f;

            switch (_animState)
            {
                case RigAnimState.Idle:
                {
                    float breath = Mathf.Sin(Time.time * 2.6f);
                    pelvisY = breath * 1.6f;
                    torsoZ = breath * 1.1f;
                    headZ = -breath * 0.8f;
                    armFU = breath * 1.8f;
                    armBU = -breath * 1.6f;
                    break;
                }
                case RigAnimState.Move:
                {
                    float stride = Mathf.Sin(p * Mathf.PI * 2f);
                    pelvisY = Mathf.Abs(stride) * 3.5f;
                    legFU = stride * 16f;
                    legBU = -stride * 16f;
                    legFL = Mathf.Max(0f, -stride) * 18f;
                    legBL = Mathf.Max(0f, stride) * 18f;
                    armFU = -stride * 10f;
                    armBU = stride * 10f;
                    break;
                }
                case RigAnimState.Punch:
                case RigAnimState.Attack:
                case RigAnimState.Heavy:
                {
                    float swing = Mathf.Sin(p * Mathf.PI);
                    torsoZ = -10f * swing;
                    armFU = 42f * swing;
                    armFL = -18f * swing;
                    armBU = 16f * swing;
                    break;
                }
                case RigAnimState.Block:
                {
                    float hold = Mathf.Sin(p * Mathf.PI);
                    armBU = 22f * hold;
                    armBL = 16f * hold;
                    torsoZ = 4f * hold;
                    break;
                }
                case RigAnimState.Hit:
                case RigAnimState.Sever_Disarm:
                {
                    float recoil = Mathf.Sin(p * Mathf.PI);
                    torsoZ = 12f * recoil;
                    headZ = 8f * recoil;
                    pelvisY = -recoil * 3f;
                    break;
                }
                case RigAnimState.Defeat:
                {
                    float fall = Mathf.Clamp01(t / 0.45f);
                    pelvisY = -70f * fall;
                    torsoZ = 70f * fall;
                    break;
                }
            }

            if (_uoSeveredLegs)
            {
                // Upright one-legged limp: do not fold the body over.
                legBL = 0f;
                legFU *= 0.35f;
                if (_animState == RigAnimState.Defeat)
                {
                    torsoZ *= 0.25f;
                    pelvisY *= 0.35f;
                }
            }

            _uoPelvis.anchoredPosition = new Vector2(0f, pelvisY);
            _uoTorso.localRotation = Quaternion.Euler(0f, 0f, torsoZ);
            _uoHead.localRotation = Quaternion.Euler(0f, 0f, headZ);
            _uoArmBU.localRotation = Quaternion.Euler(0f, 0f, armBU);
            _uoArmBL.localRotation = Quaternion.Euler(0f, 0f, armBL);
            _uoArmFU.localRotation = Quaternion.Euler(0f, 0f, armFU);
            _uoArmFL.localRotation = Quaternion.Euler(0f, 0f, armFL);
            _uoLegBU.localRotation = Quaternion.Euler(0f, 0f, legBU);
            _uoLegBL.localRotation = Quaternion.Euler(0f, 0f, legBL);
            _uoLegFU.localRotation = Quaternion.Euler(0f, 0f, legFU);
            _uoLegFL.localRotation = Quaternion.Euler(0f, 0f, legFL);
            SyncUoShadows();
        }

        void BuildUoShadows(float canvasH, float scale)
        {
            var shader = Shader.Find("UI/PaperDollCastShadow");
            if (shader == null) shader = Resources.Load<Shader>("Shaders/PaperDollCastShadow");
            if (shader == null) return;
            _uoShadowMat = new Material(shader);
            _uoShadowMat.SetFloat("_Shear", _uoEnemy ? 0.80f : 0.75f);
            _uoShadowMat.SetFloat("_Squash", _uoEnemy ? 0.314f : 0.295f);
            var sources = new System.Collections.Generic.List<Image>(_uoImages);
            for (int i = 0; i < sources.Count; i++)
                AddUoShadowCopy(sources[i]);
        }

        void AddUoShadowCopy(Image source)
        {
            if (source == null || _uoShadowMat == null) return;
            var go = new GameObject(source.name + "_Shadow", typeof(RectTransform), typeof(CanvasRenderer), typeof(Image));
            if (_uoShadowRoot == null)
            {
                var rootGo = new GameObject("UoShadowRoot", typeof(RectTransform));
                rootGo.transform.SetParent(_uoRoot, false);
                _uoShadowRoot = rootGo.GetComponent<RectTransform>();
                _uoShadowRoot.anchorMin = _uoShadowRoot.anchorMax = new Vector2(0.5f, 0.5f);
                _uoShadowRoot.pivot = new Vector2(0.5f, 0.5f);
                _uoShadowRoot.anchoredPosition = Vector2.zero;
                _uoShadowRoot.sizeDelta = Vector2.zero;
                _uoShadowRoot.SetAsFirstSibling();
            }
            go.transform.SetParent(_uoShadowRoot, false);
            var img = go.GetComponent<Image>();
            img.raycastTarget = false;
            img.preserveAspect = false;
            img.sprite = source.sprite;
            img.material = null;
            img.color = new Color(0.10f, 0.08f, 0.05f, 0.34f);
            var fx = go.AddComponent<PaperDollCastShadowEffect>();
            fx.Shear = _uoEnemy ? 0.80f : 0.75f;
            fx.Squash = _uoEnemy ? 0.314f : 0.295f;
            var rt = img.rectTransform;
            var src = source.rectTransform;
            rt.anchorMin = src.anchorMin;
            rt.anchorMax = src.anchorMax;
            rt.pivot = src.pivot;
            rt.sizeDelta = src.sizeDelta;
            rt.anchoredPosition = src.anchoredPosition;
            rt.localRotation = Quaternion.identity;
            rt.localScale = Vector3.one;
            _uoShadowImages.Add(img);
            _uoShadowSources.Add(source);
            _uoImages.Add(img);
        }

        void SyncUoShadows()
        {
            if (_uoShadowMat == null || _uoRoot == null) return;
            float canvasH = _uoEnemy ? 463f : 496f;
            float footY = _uoEnemy ? 460f : 479f;
            float offsetLocal = 250f * (1f - footY / canvasH);
            float ground = offsetLocal;
            float spriteBottom = float.PositiveInfinity;
            var cornerBuf = new Vector3[4];
            for (int k = 0; k < _uoShadowSources.Count; k++)
            {
                var srcImg = _uoShadowSources[k];
                if (srcImg == null || !srcImg.enabled || srcImg.sprite == null) continue;
                srcImg.rectTransform.GetWorldCorners(cornerBuf);
                for (int c = 0; c < 4; c++)
                {
                    float ly = _uoRoot.InverseTransformPoint(cornerBuf[c]).y;
                    if (ly < spriteBottom) spriteBottom = ly;
                }
            }
            // Rotated limb quads extend below the feet, so do not use their AABB.
            // Anchor the ground to the pelvis, which stays near the standing height.
            if (_uoPelvis != null)
            {
                float pelvisY = _uoRoot.InverseTransformPoint(_uoPelvis.position).y;
                float drop = _uoEnemy ? 127.3f : 138.4f;
                ground = pelvisY - drop;
            }
            else if (!float.IsPositiveInfinity(spriteBottom)) ground = spriteBottom + offsetLocal;
            _uoShadowMat.SetFloat("_GroundY", ground);
            if (_uoStump != null && !_uoShadowSources.Contains(_uoStump))
                AddUoShadowCopy(_uoStump);
            for (int i = 0; i < _uoShadowImages.Count; i++)
            {
                var src = _uoShadowSources[i];
                var sh = _uoShadowImages[i];
                if (src == null || sh == null) continue;
                sh.sprite = src.sprite;
                sh.enabled = src.enabled && src.sprite != null && src.gameObject.activeInHierarchy;
                sh.rectTransform.position = src.rectTransform.position;
                sh.rectTransform.rotation = src.rectTransform.rotation;
                Vector3 srcScale = src.rectTransform.lossyScale;
                Vector3 parentScale = _uoShadowRoot.lossyScale;
                sh.rectTransform.localScale = new Vector3(
                    parentScale.x != 0f ? srcScale.x / parentScale.x : 1f,
                    parentScale.y != 0f ? srcScale.y / parentScale.y : 1f,
                    1f);
                sh.rectTransform.sizeDelta = src.rectTransform.sizeDelta;
                sh.rectTransform.pivot = src.rectTransform.pivot;
                var fx = sh.GetComponent<PaperDollCastShadowEffect>();
                if (fx != null)
                {
                    fx.Space = _uoRoot;
                    fx.GroundLocalY = ground;
                    fx.Shear = _uoEnemy ? 0.80f : 0.75f;
                    fx.Squash = _uoEnemy ? 0.314f : 0.295f;
                    sh.SetVerticesDirty();
                }
            }
        }

        public void SetUoGear(bool armor, bool boots, bool shield, bool weapon)
        {
            _uoGearArmor = armor;
            _uoGearBoots = boots;
            _uoGearShieldOn = shield;
            _uoGearWeaponOn = weapon;
            if (_uoDoll) ApplyUoGearVisual();
        }

        Image AddUoGearPart(RectTransform bone, string key, Joint joint, float canvasW, float canvasH, float scale)
        {
            var img = AddUoPart(bone, key, joint, canvasW, canvasH, scale);
            img.enabled = false;
            return img;
        }

        void ApplyUoGearVisual()
        {
            if (_uoEnemy || _uoRoot == null) return;
            float canvasW = 1085f, canvasH = 496f, scale = 250f / canvasH;
            if (_uoGearArmorTorso == null && _uoTorso != null)
            {
                _uoGearArmorTorso = AddUoGearPart(_uoTorso, "uopd_hero_armor_torso", new Joint(548, 232), canvasW, canvasH, scale);
                _uoGearArmorArmB = AddUoGearPart(_uoArmBU, "uopd_hero_armor_armB_upper", new Joint(524, 126), canvasW, canvasH, scale);
                _uoGearArmorArmF = AddUoGearPart(_uoArmFU, "uopd_hero_armor_armF_upper", new Joint(604, 152), canvasW, canvasH, scale);
                _uoGearBootsB = AddUoGearPart(_uoLegBL, "uopd_hero_boots_legB_lower", new Joint(510, 332), canvasW, canvasH, scale);
                _uoGearBootsF = AddUoGearPart(_uoLegFL, "uopd_hero_boots_legF_lower", new Joint(612, 320), canvasW, canvasH, scale);
                _uoGearShield = AddUoGearPart(_uoArmBL, "uopd_hero_shield", new Joint(530, 188), canvasW, canvasH, scale);
                _uoGearWeapon = AddUoGearPart(_uoArmFL, "uopd_hero_weapon", new Joint(638, 180), canvasW, canvasH, scale);
                AddUoShadowCopy(_uoGearArmorTorso);
                AddUoShadowCopy(_uoGearArmorArmB);
                AddUoShadowCopy(_uoGearArmorArmF);
                AddUoShadowCopy(_uoGearBootsB);
                AddUoShadowCopy(_uoGearBootsF);
                AddUoShadowCopy(_uoGearShield);
                AddUoShadowCopy(_uoGearWeapon);
            }
            SetGearEnabled(_uoGearArmorTorso, _uoGearArmor);
            SetGearEnabled(_uoGearArmorArmB, _uoGearArmor);
            SetGearEnabled(_uoGearArmorArmF, _uoGearArmor);
            SetGearEnabled(_uoGearBootsB, _uoGearBoots && !_uoSeveredLegs);
            SetGearEnabled(_uoGearBootsF, _uoGearBoots);
            SetGearEnabled(_uoGearShield, _uoGearShieldOn);
            SetGearEnabled(_uoGearWeapon, _uoGearWeaponOn);
        }

        static void SetGearEnabled(Image img, bool on)
        {
            if (img != null) img.enabled = on && img.sprite != null;
        }
    }
}
