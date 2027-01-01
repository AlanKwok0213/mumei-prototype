using UnityEngine;
using UnityEngine.UI;

namespace Mumei
{
    /// <summary>
    /// Battle-screen preview that swaps the left-side paper-doll protagonist for the
    /// Tripo 3D model (RenderTexture + RawImage). Toggle with PrefKey / IsEnabled —
    /// paper-doll assets and code stay intact.
    /// </summary>
    public class TripoProtagonistPreview : MonoBehaviour
    {
        public const string PrefKey = "mumei.tripo.preview";
        public const string ResourcePath = "Models/TripoProtagonist";
        const int PreviewLayer = 31;

        public static bool IsEnabled
        {
            get => PlayerPrefs.GetInt(PrefKey, 1) != 0;
            set
            {
                PlayerPrefs.SetInt(PrefKey, value ? 1 : 0);
                PlayerPrefs.Save();
            }
        }

        public RectTransform Root { get; private set; }

        RenderTexture _rt;
        Camera _cam;
        GameObject _stage;
        RawImage _image;
        GameObject _model;
        bool _framed;
        readonly System.Collections.Generic.Dictionary<string, AnimationClip> _clips =
            new System.Collections.Generic.Dictionary<string, AnimationClip>();
        AnimationClip _clip;
        float _clipTime;
        bool _clipLoop = true;
        public string CurrentClip { get; private set; }
        public System.Collections.Generic.IEnumerable<string> ClipNames => _clips.Keys;

        public static TripoProtagonistPreview Attach(Transform combatRoot, Vector2 playerSpot, float uiScale)
        {
            for (int i = combatRoot.childCount - 1; i >= 0; i--)
            {
                var child = combatRoot.GetChild(i);
                if (child.name == "TripoProtagonistPreview")
                    Object.Destroy(child.gameObject);
            }

            var go = new GameObject("TripoProtagonistPreview", typeof(RectTransform));
            go.transform.SetParent(combatRoot, false);
            var preview = go.AddComponent<TripoProtagonistPreview>();
            preview.Build(playerSpot, uiScale);
            return preview;
        }

        // Preserve saved build indices. Giants and undead are hostile NPCs only.
        static readonly string[] Bodies = {
            "AnimeA", "AnimeB", "AnimeC", "Alternate/AnimeC",
            "AnimeD", "Alternate/AnimeA", "Alternate/AnimeB", "Alternate/AnimeD"
        };
        static readonly Vector4[] Tints =
        {
            new Vector4(1.12f,1.24f,1.38f,1), Vector4.one,
            new Vector4(.82f,.71f,.63f,1), new Vector4(.55f,.43f,.39f,1)
        };

        PlayerMotion motion;
        Mesh _scenery;
        Material _masonry;
        Vector2 _home;
        float _units;
        Vector4 _sun;

        public void SetStage(Graphic painting, bool prison = false, bool terrace = false)
        {
            // Keep the small UI anchor for combat motion, but draw scenery and rig
            // through one off-centre camera, behind all interactive canvas layers.
            _home = Root.anchoredPosition;
            _units = 1.26f / Root.sizeDelta.y;
            _sun = prison ? new Vector4(.39f,.105f,.94f,1) : new Vector4(.54f,.09f,.56f,1);
            var centre = _home + Vector2.up * Root.sizeDelta.y * .5f;
            _rt.Release();
            _rt.width = 1920;
            _rt.height = 1080;
            _rt.Create();
            _cam.farClipPlane = 12;
            _cam.projectionMatrix = Matrix4x4.Ortho((-640-centre.x)*_units,(640-centre.x)*_units,
                (-360-centre.y)*_units,(360-centre.y)*_units,.1f,12);
            _image.enabled = false;
            var room = new GameObject("Stage geometry", typeof(MeshFilter), typeof(MeshRenderer));
            room.layer = PreviewLayer;
            room.transform.SetParent(_stage.transform,false);
            float foot = 180 - (centre.y - .5f/_units)*.5f;
            float horizon = prison ? 214 : foot-(terrace ? 23 : 48);
            float rear = 320+4*(360-horizon);
            float scale = 2*_units;
            room.transform.localScale = Vector3.one*scale;
            room.transform.localPosition = new Vector3(-centre.x*_units,-.5f,3-(320+4*(360-foot))*scale);
            var vertices = new System.Collections.Generic.List<Vector3>();
            var indices = new System.Collections.Generic.List<int>();
            Vector3 Point(float x, float y, float z) => new Vector3(x-320,440-y-z*.25f,z);
            void Quad(Vector3 a, Vector3 b, Vector3 c, Vector3 d)
            {
                int i = vertices.Count;
                vertices.AddRange(new[] {a,b,c,d});
                indices.AddRange(new[] {i,i+1,i+2,i,i+2,i+3});
            }
            Quad(Point(0,horizon,rear),Point(640,horizon,rear),Point(640,360,320),Point(0,360,320));
            Quad(Point(84,0,rear),Point(450,0,rear),Point(450,horizon,rear),Point(84,horizon,rear));
            foreach (int side in new[] {0,640})
            {
                int back = side == 0 ? 84 : 450;
                float edge = horizon + (side == 0 ? 18 : 36);
                float depth = rear-4*(edge-horizon);
                Quad(Point(side,0,depth),Point(back,0,rear),Point(back,horizon,rear),Point(side,edge,depth));
            }
            // Raised stone plinths indoors; timber bollards and rails outdoors.
            int propStart = vertices.Count;
            void Block(float x, float y, float width, float height, float z, float depth)
            {
                var a = new Vector3(x-320,y,z);
                var b = a+Vector3.right*width;
                var up = Vector3.up*height;
                var back = Vector3.forward*depth;
                Quad(a,b,b+up,a+up);
                Quad(a,a+up,a+up+back,a+back);
                Quad(b,b+up,b+up+back,b+back);
                Quad(a+up,b+up,b+up+back,a+up+back);
            }
            foreach (int x in prison ? new[] {88,426} : new[] {36,90,546,600})
            {
                Block(x,0,prison?19:10,prison?220:53,rear-40,18);
                Block(x-3,0,prison?25:16,12,rear-44,25);
                Block(x-2,prison?24:49,prison?23:14,6,rear-42,22);
            }
            if (!prison)
                foreach (int x in new[] {0,535}) Block(x,32,105,7,rear-32,7);
            _scenery = new Mesh { name = "Projected stage" };
            _scenery.SetVertices(vertices);
            var flags = new Vector2[vertices.Count];
            for (int i = propStart; i < flags.Length; i++) flags[i] = Vector2.right;
            _scenery.uv = flags;
            _scenery.SetTriangles(indices,0);
            room.GetComponent<MeshFilter>().sharedMesh = _scenery;
            _masonry = new Material(Resources.Load<Shader>("Models/PrisonDawn"));
            _masonry.mainTexture = painting.mainTexture;
            _masonry.SetFloat("_Rear",rear);
            _masonry.SetFloat("_Indoor",prison ? 1 : 0);
            _masonry.SetFloat("_Terrace",terrace ? 1 : 0);
            room.GetComponent<MeshRenderer>().sharedMaterial = _masonry;
            var surface = new GameObject("LiveStage", typeof(RawImage)).GetComponent<RawImage>();
            surface.transform.SetParent(painting.transform, false);
            surface.transform.SetAsFirstSibling();
            surface.rectTransform.sizeDelta = painting.rectTransform.sizeDelta;
            surface.raycastTarget = false;
            surface.texture = _rt;
            RenderBody();
        }
        public static TripoProtagonistPreview CreateBodyPreview(Transform parent, PlayerProgress player, Vector2 spot, float height)
        {
            var go = new GameObject("BodyPreview", typeof(RectTransform));
            go.transform.SetParent(parent, false);
            var preview = go.AddComponent<TripoProtagonistPreview>();
            preview.Build(spot, 1f, true);
            preview.Root.sizeDelta = new Vector2(height * .8f, height);
            preview.ShowBody(player);
            return preview;
        }

        public void PlayMove(PlayerMove action) => motion.Play(action);

        public void ShowBody(PlayerProgress player)
        {
            ShowCharacter(player, Bodies[Mathf.Clamp(player.BodyBuild, 0, Bodies.Length - 1)]);
        }

        public void ShowCharacter(PlayerProgress player, string character)
        {
            string path = "Characters/" + character;
            if (!_model || _model.name != path)
            {
                if (_model)
                {
                    _model.SetActive(false);
                    Destroy(_model);
                }
                _model = Instantiate(Resources.Load<GameObject>(path), _stage.transform, false);
                _model.transform.localPosition = new Vector3(0, -.5f, 3);
                _model.name = path;
                motion = _model.GetComponent<PlayerMotion>();
                motion.Bind();
                SetLayerRecursive(_model, PreviewLayer);
            }
            var properties = new MaterialPropertyBlock();
            properties.SetFloat("_GroundShadow", 1);
            properties.SetVector("_SkinTint", Tints[Mathf.Clamp(player.Skin, 0, Tints.Length - 1)]);
            foreach (var renderer in _model.GetComponentsInChildren<SkinnedMeshRenderer>(true))
            {
                properties.SetFloat("_Face", renderer.transform.parent.name == "Head" ? 1 : 0);
                renderer.SetPropertyBlock(properties);
            }
            motion.DressHead(player);
            foreach (BodyPart part in System.Enum.GetValues(typeof(BodyPart)))
                _model.transform.Find(part.ToString()).gameObject.SetActive((player.MissingLimbs & (1 << (int)part)) == 0);
            RenderBody();
        }

        void RenderBody()
        {
            _stage.SetActive(true);
            motion.Sample();
            if (_scenery)
                _model.transform.localPosition = new Vector3(0,-.5f,3)+(Vector3)((Root.anchoredPosition-_home)*_units);
            Shader.SetGlobalVector("_StageSun", _sun);
            try { _cam.Render(); }
            finally
            {
                Shader.SetGlobalVector("_StageSun", Vector4.zero);
                _stage.SetActive(false);
            }
        }

        void Build(Vector2 playerSpot, float uiScale, bool bodyOnly = false)
        {
            Root = GetComponent<RectTransform>();
            Root.anchorMin = Root.anchorMax = new Vector2(0.5f, 0.5f);
            Root.pivot = new Vector2(0.5f, 0f);
            Root.anchoredPosition = playerSpot;
            // Match paper-doll canonical frame (280x360) at the combat scale.
            Root.sizeDelta = new Vector2(300f, 400f) * uiScale;

            _image = gameObject.AddComponent<RawImage>();
            _image.raycastTarget = false;
            _image.color = Color.white;

            _rt = new RenderTexture(640, 960, 24, RenderTextureFormat.ARGB32);
            _rt.name = "TripoPreviewRT";
            _rt.Create();
            _image.texture = _rt;

            _stage = new GameObject("TripoPreviewStage");
            Object.DontDestroyOnLoad(_stage);
            _stage.transform.position = new Vector3(0f, -200f, 0f);
            if (bodyOnly)
            {
                _rt.Release();
                _rt.width = 768;
                _rt.height = 960;
                _rt.Create();
                _stage.transform.position = new Vector3(0, -400, 0);
                _cam = _stage.AddComponent<Camera>();
                _cam.enabled = false;
                _cam.orthographic = true;
                _cam.orthographicSize = .63f;
                _cam.clearFlags = CameraClearFlags.SolidColor;
                _cam.backgroundColor = Color.clear;
                _cam.cullingMask = 1 << PreviewLayer;
                _cam.targetTexture = _rt;
                _cam.farClipPlane = 6;
                return;
            }

            var prefab = Resources.Load<GameObject>(ResourcePath);
            if (prefab == null)
            {
                Debug.LogError("TripoProtagonistPreview: missing Resources/" + ResourcePath);
                return;
            }

            _model = Object.Instantiate(prefab, _stage.transform);
            _model.name = "TripoProtagonistInstance";
            _model.transform.localPosition = Vector3.zero;
            _model.transform.localRotation = Quaternion.identity;
            _model.transform.localScale = Vector3.one;
            StripJunkMeshes(_model);
            SetLayerRecursive(_model, PreviewLayer);

            // Soft key + fill so the white mask and shorts read clearly on the battle plate.
            AddLight(_stage.transform, "Key", new Vector3(0.4f, 1.2f, -0.6f), Quaternion.Euler(40f, -25f, 0f), 1.15f);
            AddLight(_stage.transform, "Fill", new Vector3(-0.8f, 0.6f, -0.4f), Quaternion.Euler(25f, 50f, 0f), 0.45f);
            AddLight(_stage.transform, "Rim", new Vector3(0.2f, 0.8f, 1.0f), Quaternion.Euler(20f, 160f, 0f), 0.35f);
            RenderSettings.ambientLight = new Color(0.45f, 0.45f, 0.48f);

            var camGo = new GameObject("TripoPreviewCam");
            camGo.transform.SetParent(_stage.transform, false);
            SetLayerRecursive(camGo, PreviewLayer);
            _cam = camGo.AddComponent<Camera>();
            _cam.clearFlags = CameraClearFlags.SolidColor;
            _cam.backgroundColor = new Color(0f, 0f, 0f, 0f);
            _cam.orthographic = true;
            _cam.nearClipPlane = 0.01f;
            _cam.farClipPlane = 50f;
            _cam.targetTexture = _rt;
            _cam.cullingMask = 1 << PreviewLayer;
            _cam.depth = 20;
            _cam.enabled = false; // manual Render()

            // Keep the main camera from drawing the offscreen stage.
            if (Camera.main != null)
                Camera.main.cullingMask &= ~(1 << PreviewLayer);

            foreach (var r in _model.GetComponentsInChildren<Renderer>(true))
                foreach (var m in r.sharedMaterials)
                    Debug.Log("TRIPO_MAT_BEFORE " + r.name + " " + (m == null ? "null" : m.name + " shader=" + m.shader.name + " color=" + (m.HasProperty("_Color") ? m.color.ToString() : "-") + " tex=" + (m.HasProperty("_MainTex") && m.mainTexture != null ? m.mainTexture.name : "none") + " metal=" + (m.HasProperty("_Metallic") ? m.GetFloat("_Metallic").ToString() : "-") + " gloss=" + (m.HasProperty("_Glossiness") ? m.GetFloat("_Glossiness").ToString() : "-") + " mode=" + (m.HasProperty("_Mode") ? m.GetFloat("_Mode").ToString() : "-")));
            UpgradeMaterials(_model);
            foreach (var r in _model.GetComponentsInChildren<Renderer>(true))
            {
                var mf = r as SkinnedMeshRenderer;
                Debug.Log("TRIPO_REND " + r.name + " mats=" + r.sharedMaterials.Length + " submeshes=" + (mf != null && mf.sharedMesh != null ? mf.sharedMesh.subMeshCount + " uv=" + mf.sharedMesh.uv.Length + " verts=" + mf.sharedMesh.vertexCount : "-"));
                foreach (var m in r.sharedMaterials)
                {
                    if (m == null) continue;
                    var sb = new System.Text.StringBuilder("TRIPO_MAT_AFTER " + r.name + " " + m.name + " shader=" + m.shader.name + " queue=" + m.renderQueue + " kw=" + string.Join(",", m.shaderKeywords));
                    foreach (var prop in new[] { "_MainTex", "_BumpMap", "_MetallicGlossMap", "_EmissionMap", "_OcclusionMap", "_DetailAlbedoMap" })
                        if (m.HasProperty(prop)) sb.Append(" " + prop + "=" + (m.GetTexture(prop) != null ? m.GetTexture(prop).name : "none"));
                    foreach (var prop in new[] { "_Metallic", "_Glossiness", "_BumpScale", "_Mode", "_SrcBlend", "_DstBlend", "_ZWrite", "_Cull" })
                        if (m.HasProperty(prop)) sb.Append(" " + prop + "=" + m.GetFloat(prop));
                    if (m.HasProperty("_Color")) sb.Append(" color=" + m.color);
                    Debug.Log(sb.ToString());
                }
            }
            LoadClips();
            // Battle idle is the combat stance clip, played on the rig (no pose baked into the mesh).
            PlayClip("combat_stance", true);
            SampleCurrent();
            FrameModel();
            HideCrackMesh();
            // Mask shrink 0.86 and the 8 mm forward move are baked into TripoProtagonist.fbx
            // (same as mask_fists_fix/stance_mask_fists.glb). Do not shrink again here.
            // ShrinkMask();
            FrameModel();
            // Remember the unscaled framing. ExpandForDice() re-aims at the bounds center,
            // and scaling shrinks that center downward, which lifted the feet on screen.
            RememberFramingLook();
            // The framed 3D protagonist reads much larger than the enemy and the layout
            // reference. Scale the model about its root (at the feet) after framing so the
            // camera and the dice keep their size.
            ApplyPreviewScale();
            ExpandForDice();
            PlaceDice();
            AddDicePlaque();
            _cam.Render();
            var captureDir = System.Environment.GetEnvironmentVariable("TRIPO_OUT");
            if (!string.IsNullOrEmpty(captureDir)) DumpPreviewRT(captureDir);
        }


        void HideCrackMesh()
        {
            if (_model == null) return;
            foreach (var r in _model.GetComponentsInChildren<Renderer>(true))
            {
                // Mesh_0 is the charcoal crack geometry sitting on the white mask.
                // Hiding it leaves the plain white mask with eye holes only.
                if (r.name == "Mesh_0")
                {
                    r.enabled = false;
                    Debug.Log("TRIPO_HIDE_CRACK " + r.name);
                }
            }
        }

        void ShrinkMask()
        {
            if (_model == null) return;
            foreach (var smr in _model.GetComponentsInChildren<SkinnedMeshRenderer>(true))
            {
                if (smr.name != "Mesh_0_001" || smr.sharedMesh == null) continue;
                var mesh = Object.Instantiate(smr.sharedMesh);
                mesh.name = smr.sharedMesh.name + "_smaller";
                var verts = mesh.vertices;
                Vector3 mn = verts[0], mx = verts[0];
                for (int i = 1; i < verts.Length; i++)
                {
                    mn = Vector3.Min(mn, verts[i]);
                    mx = Vector3.Max(mx, verts[i]);
                }
                Vector3 c = (mn + mx) * 0.5f;
                var b = mesh.bounds;
                Debug.Log("TRIPO_MASK_VERTS min=" + mn + " max=" + mx + " center=" + c + " boundsCenter=" + b.center + " boundsSize=" + b.size);
                const float scale = 0.86f;
                for (int i = 0; i < verts.Length; i++)
                    verts[i] = c + (verts[i] - c) * scale;
                mesh.vertices = verts;
                mesh.RecalculateBounds();
                mesh.RecalculateNormals();
                smr.sharedMesh = mesh;
                Debug.Log("TRIPO_MASK_SHRINK scale=" + scale + " center=" + c + " bounds=" + b.size);
            }
        }

        float _worldPerUiX;
        float _worldPerUiY;
        Vector2 _viewMin;
        Vector2 _viewSize;
        float _feetY;
        Vector3 _feetWorld;

        void ExpandForDice()
        {
            if (_cam == null || Root == null || _model == null) return;

            var renderers = _model.GetComponentsInChildren<Renderer>();
            var b = renderers[0].bounds;
            for (int i = 1; i < renderers.Length; i++)
                if (renderers[i].enabled) b.Encapsulate(renderers[i].bounds);
            _feetY = b.min.y;
            _feetWorld = new Vector3(b.center.x, b.min.y, b.center.z);

            // Pitch down so the cube tops and a side face are visible.
            // Keep the look point from before the preview scale, so the smaller
            // protagonist stays on the same ground line instead of being re-centered upward.
            Vector3 look = _framingLookSet ? _framingLook : b.center;
            float dist = Vector3.Distance(_cam.transform.position, look);
            if (dist < 0.1f) dist = 2f;
            const float pitch = 22f;
            Quaternion yaw = Quaternion.Euler(pitch, 0f, 0f);
            _cam.transform.position = look + yaw * new Vector3(0f, 0f, -dist);
            _cam.transform.rotation = Quaternion.LookRotation(look - _cam.transform.position, Vector3.up);

            Vector2 origSize = Root.sizeDelta;
            Vector2 origPos = Root.anchoredPosition;
            float origLeft = origPos.x - origSize.x * 0.5f;
            float origBottom = origPos.y;
            float origTop = origBottom + origSize.y;
            float origRight = origLeft + origSize.x;

            float newLeft = origLeft;
            float newRight = 168f;
            float newBottom = -158f;
            float newTop = origTop;

            float uiPerPxX = origSize.x / 640f;
            float uiPerPxY = origSize.y / 960f;
            int newPxW = Mathf.Max(640, Mathf.RoundToInt((newRight - newLeft) / uiPerPxX));
            int newPxH = Mathf.Max(960, Mathf.RoundToInt((newTop - newBottom) / uiPerPxY));
            // Keep the same world units per pixel as the original framing.
            float worldPerPx = (2f * _cam.orthographicSize) / 960f;
            _cam.orthographicSize = worldPerPx * newPxH * 0.5f;

            var old = _rt;
            _rt = new RenderTexture(newPxW, newPxH, 24, RenderTextureFormat.ARGB32);
            _rt.name = "TripoPreviewRT";
            _rt.Create();
            _cam.targetTexture = _rt;
            _cam.aspect = (float)newPxW / newPxH;
            _image.texture = _rt;
            if (old != null) old.Release();

            Root.pivot = new Vector2(0f, 0f);
            Root.anchoredPosition = new Vector2(newLeft, newBottom);
            Root.sizeDelta = new Vector2(newRight - newLeft, newTop - newBottom);

            // Shift camera so the original view stays in the same place on screen.
            float origCenterPxX = 320f;
            float origCenterPxY = (origBottom - newBottom) / uiPerPxY + 480f;
            float newCenterPxX = newPxW * 0.5f;
            float newCenterPxY = newPxH * 0.5f;
            float dxPx = origCenterPxX - newCenterPxX;
            float dyPx = origCenterPxY - newCenterPxY;
            // Move camera opposite the desired screen shift of the old center.
            Vector3 shift = -_cam.transform.right * (dxPx * worldPerPx) - _cam.transform.up * (dyPx * worldPerPx);
            _cam.transform.position += shift;

            _viewMin = new Vector2(newLeft, newBottom);
            _spotOffset = _viewMin - origPos;
            _spotOffsetSet = true;
            _viewSize = Root.sizeDelta;
            _worldPerUiX = (2f * _cam.orthographicSize * _cam.aspect) / _viewSize.x;
            _worldPerUiY = (2f * _cam.orthographicSize) / _viewSize.y;
            Debug.Log("TRIPO_FEET_UI " + WorldToUi(_feetWorld));
            Debug.Log("TRIPO_VIEW origSize=" + origSize + " origPos=" + origPos + " newRect=" + _viewMin + " " + _viewSize
                + " rt=" + newPxW + "x" + newPxH + " ortho=" + _cam.orthographicSize
                + " feet=" + _feetWorld + " cam=" + _cam.transform.position + " rot=" + _cam.transform.eulerAngles);
        }

        Vector2 WorldToUi(Vector3 world)
        {
            Vector3 v = _cam.WorldToViewportPoint(world);
            return new Vector2(_viewMin.x + v.x * _viewSize.x, _viewMin.y + v.y * _viewSize.y);
        }

        void PlaceDice()
        {
            if (_stage == null || _cam == null) return;
            // Default battle preview shows the base three dice. die_heavy stays available
            // for the later rule where an equipped weapon or job can add dice.
            string[] names = { "die_attack", "die_defense", "die_heal" };
            // Blueprint dice sit close together, centers about 45 UI apart.
            float[] uiX = { -41.25f, -3.25f, 40.75f };
            float uiY = -60f; // bottoms sit on the path between the fighters, matching the latest blueprint
            var shader = Shader.Find("Standard") ?? Shader.Find("Diffuse");
            var shadowShader = Shader.Find("Mumei/TripoShadowBlob");

            for (int i = 0; i < names.Length; i++)
            {
                var prefab = Resources.Load<GameObject>("Models/Dice3D/" + names[i]);
                if (prefab == null)
                {
                    Debug.LogError("TRIPO_DICE missing " + names[i]);
                    continue;
                }
                var die = Object.Instantiate(prefab, _stage.transform);
                die.name = "BattleDie3D_" + names[i];
                die.transform.localRotation = Quaternion.Euler(0f, 180f - 18f + i * 11f, 0f);
                die.transform.localScale = Vector3.one;
                SetLayerRecursive(die, PreviewLayer);

                var tex = Resources.Load<Texture2D>("Models/Dice3D/" + names[i] + "_atlas");
                foreach (var r in die.GetComponentsInChildren<Renderer>(true))
                {
                    var mats = r.materials;
                    for (int m = 0; m < mats.Length; m++)
                    {
                        if (mats[m] == null) continue;
                        if (shader != null) mats[m].shader = shader;
                        if (tex != null && mats[m].HasProperty("_MainTex")) mats[m].mainTexture = tex;
                        if (mats[m].HasProperty("_Color")) mats[m].color = Color.white;
                        if (mats[m].HasProperty("_Glossiness")) mats[m].SetFloat("_Glossiness", 0.06f);
                        if (mats[m].HasProperty("_Metallic")) mats[m].SetFloat("_Metallic", 0.02f);
                    }
                    r.materials = mats;
                }

                // Scale so the cube is about 62 UI units wide.
                var rb = die.GetComponentInChildren<Renderer>().bounds;
                float targetWorld = 43f * _worldPerUiX;
                float cur = Mathf.Max(rb.size.x, 0.0001f);
                float s = targetWorld / cur;
                die.transform.localScale = Vector3.one * s;

                // Put bottom on the ground plane of the protagonist feet.
                rb = die.GetComponentInChildren<Renderer>().bounds;
                Vector3 pos = die.transform.position;
                pos.y += _feetY - rb.min.y;
                die.transform.position = pos;

                // Solve ground-plane placement from measured screen response.
                System.Func<Vector2> projectBottom = () =>
                {
                    var bb = die.GetComponentInChildren<Renderer>().bounds;
                    return WorldToUi(new Vector3(bb.center.x, bb.min.y, bb.center.z));
                };
                Vector2 target = new Vector2(uiX[i], uiY);
                for (int iter = 0; iter < 6; iter++)
                {
                    Vector2 ui = projectBottom();
                    Vector2 err = target - ui;
                    if (err.sqrMagnitude < 0.2f) break;
                    Vector3 origin = die.transform.position;
                    const float step = 0.05f;
                    die.transform.position = origin + Vector3.right * step;
                    Vector2 ux = projectBottom();
                    die.transform.position = origin + Vector3.forward * step;
                    Vector2 uz = projectBottom();
                    die.transform.position = origin;
                    Vector2 dx = (ux - ui) / step;
                    Vector2 dz = (uz - ui) / step;
                    float det = dx.x * dz.y - dz.x * dx.y;
                    if (Mathf.Abs(det) < 1e-5f)
                    {
                        Debug.LogWarning("TRIPO_DICE_SOLVE singular " + die.name + " dx=" + dx + " dz=" + dz);
                        break;
                    }
                    float mx = (err.x * dz.y - dz.x * err.y) / det;
                    float mz = (dx.x * err.y - err.x * dx.y) / det;
                    die.transform.position = origin + new Vector3(mx, 0f, mz);
                    rb = die.GetComponentInChildren<Renderer>().bounds;
                    pos = die.transform.position;
                    pos.y += _feetY - rb.min.y;
                    die.transform.position = pos;
                    Debug.Log("TRIPO_DICE_SOLVE " + die.name + " iter=" + iter + " ui=" + ui + " err=" + err + " dx=" + dx + " dz=" + dz + " move=" + mx + "," + mz);
                }

                rb = die.GetComponentInChildren<Renderer>().bounds;
                Vector3 bottom2 = new Vector3(rb.center.x, rb.min.y, rb.center.z);
                Debug.Log("TRIPO_DICE " + die.name + " ui=" + WorldToUi(bottom2) + " target=" + new Vector2(uiX[i], uiY) + " bounds=" + rb.size + " scale=" + s);

                if (shadowShader != null)
                {
                    var shadow = GameObject.CreatePrimitive(PrimitiveType.Quad);
                    shadow.name = "BattleDieShadow_" + i;
                    shadow.transform.SetParent(_stage.transform, false);
                    shadow.transform.position = new Vector3(rb.center.x, _feetY + 0.001f, rb.center.z);
                    shadow.transform.rotation = Quaternion.Euler(90f, 0f, 0f);
                    float sw = Mathf.Max(rb.size.x, rb.size.z) * 1.55f;
                    shadow.transform.localScale = new Vector3(sw, sw * 0.72f, 1f);
                    shadow.layer = PreviewLayer;
                    var sr = shadow.GetComponent<Renderer>();
                    sr.sharedMaterial = new Material(shadowShader);
                    sr.sharedMaterial.color = new Color(0f, 0f, 0f, 0.42f);
                    sr.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                }
            }
        }

        void DumpPreviewRT(string dir)
        {
            if (_rt == null) return;
            var prev = RenderTexture.active;
            RenderTexture.active = _rt;
            var tex = new Texture2D(_rt.width, _rt.height, TextureFormat.RGBA32, false);
            tex.ReadPixels(new Rect(0, 0, _rt.width, _rt.height), 0, 0);
            tex.Apply();
            RenderTexture.active = prev;
            System.IO.File.WriteAllBytes(System.IO.Path.Combine(dir, "preview_rt.png"), tex.EncodeToPNG());
            Debug.Log("TRIPO_SHADER " + (shaderName()));
        }

        string shaderName()
        {
            if (_model == null) return "none";
            var names = new System.Collections.Generic.List<string>();
            foreach (var r in _model.GetComponentsInChildren<Renderer>(true))
                foreach (var m in r.sharedMaterials)
                    if (m != null) names.Add(r.name + ":" + m.shader.name);
            return string.Join(",", names);
        }

        static void AddLight(Transform parent, string name, Vector3 localPos, Quaternion rot, float intensity)
        {
            var go = new GameObject(name);
            go.transform.SetParent(parent, false);
            go.transform.localPosition = localPos;
            go.transform.localRotation = rot;
            var light = go.AddComponent<Light>();
            light.type = LightType.Directional;
            light.intensity = intensity;
            light.shadows = LightShadows.None;
            SetLayerRecursive(go, PreviewLayer);
        }

        static void SetLayerRecursive(GameObject go, int layer)
        {
            go.layer = layer;
            for (int i = 0; i < go.transform.childCount; i++)
                SetLayerRecursive(go.transform.GetChild(i).gameObject, layer);
        }


        static void StripJunkMeshes(GameObject root)
        {
            var doomed = new System.Collections.Generic.List<GameObject>();
            foreach (var tr in root.GetComponentsInChildren<Transform>(true))
            {
                if (tr == null || tr.gameObject == null) continue;
                var n = tr.name;
                if (n.StartsWith("Icosphere") || n.StartsWith("Sphere") || n.StartsWith("Cube") ||
                    n.StartsWith("Cylinder") || n.StartsWith("Cone") || n == "Plane" || n.StartsWith("Torus"))
                    doomed.Add(tr.gameObject);
            }
            for (int i = 0; i < doomed.Count; i++)
                Object.DestroyImmediate(doomed[i]);
        }

        static void UpgradeMaterials(GameObject root)
        {
            // Double-sided: the body mesh has open holes, and back-face culling lets the
            // battle background show through the shorts and the mask.
            var shader = Shader.Find("Mumei/TripoDoubleSided") ?? Shader.Find("Standard") ?? Shader.Find("Legacy Shaders/Diffuse");
            if (shader == null) return;
            foreach (var r in root.GetComponentsInChildren<Renderer>(true))
            {
                var mats = r.materials;
                for (int i = 0; i < mats.Length; i++)
                {
                    var m = mats[i];
                    if (m == null) continue;
                    var col = m.HasProperty("_Color") ? m.color : Color.white;
                    var tex = m.HasProperty("_MainTex") ? m.mainTexture : null;
                    m.shader = shader;
                    if (m.HasProperty("_Color")) m.color = col;
                    // The animated FBX embeds its textures, which Unity does not bind on import.
                    if (tex == null && m.HasProperty("_MainTex") && m.name.StartsWith("tripo_mat"))
                        tex = Resources.Load<Texture2D>("Models/TripoTextures/tripo_image_7178be1f-d46b-4606-a8b9-b094b2abdceb_0_0");
                    if (tex != null && m.HasProperty("_MainTex")) m.mainTexture = tex;
                    // The Tripo meshes have open holes (shorts, mask cracks). Blender draws the
                    // back faces behind those holes, Unity culls them and shows the background
                    // through (blue marks). Draw both sides so the preview matches the GLB.
                    if (m.HasProperty("_Cull")) m.SetFloat("_Cull", 0f);
                    if (m.HasProperty("_Glossiness")) m.SetFloat("_Glossiness", 0.25f);
                    if (m.HasProperty("_Metallic")) m.SetFloat("_Metallic", 0.05f);
                }
                r.materials = mats;
            }
        }

        void FrameModel()
        {
            if (_model == null || _cam == null) return;
            var renderers = _model.GetComponentsInChildren<Renderer>();
            if (renderers.Length == 0) return;

            var b = renderers[0].bounds;
            for (int i = 1; i < renderers.Length; i++) b.Encapsulate(renderers[i].bounds);

            // If FBX stayed Z-up, height is on Z — rotate to Y-up.
            if (b.size.y < b.size.z * 0.55f)
            {
                _model.transform.localRotation = Quaternion.Euler(-90f, 180f, 0f);
                b = renderers[0].bounds;
                for (int i = 1; i < renderers.Length; i++) b.Encapsulate(renderers[i].bounds);
            }
            else
            {
                // Face the enemy on the right (3/4 toward +X) so the mask still reads.
                _model.transform.localRotation = Quaternion.Euler(0f, 140f, 0f);
                b = renderers[0].bounds;
                for (int i = 1; i < renderers.Length; i++) b.Encapsulate(renderers[i].bounds);
            }

            float height = Mathf.Max(b.size.y, 0.05f);
            float width = Mathf.Max(b.size.x, 0.05f);
            _cam.orthographicSize = Mathf.Max(height * 0.52f, width * 0.62f);

            // Feet near bottom of RawImage: bias look target slightly above center.
            Vector3 center = b.center;
            float dist = Mathf.Max(height, width) * 2.2f;
            _cam.transform.position = new Vector3(center.x, center.y + height * 0.02f, center.z - dist);
            _cam.transform.LookAt(center);
            _framed = true;
        }

        void LoadClips()
        {
            _clips.Clear();
            foreach (var c in Resources.LoadAll<AnimationClip>(ResourcePath))
            {
                if (c == null) continue;
                string n = c.name;
                int bar = n.LastIndexOf('|');
                if (bar >= 0) n = n.Substring(bar + 1);
                n = n.Trim();
                if (n.StartsWith("__preview")) continue;
                _clips[n] = c;
                Debug.Log("TripoProtagonistPreview clip: " + c.name + " -> " + n + " len=" + c.length.ToString("0.00") + "s legacy=" + c.legacy);
            }
        }

        /// <summary>Play an imported clip by short name: combat_stance, punch, run, standing_relax.</summary>
        public bool PlayClip(string name, bool loop)
        {
            if (!_clips.TryGetValue(name, out var clip) || clip == null)
            {
                Debug.LogWarning("TripoProtagonistPreview: clip not found " + name + " (have: " + string.Join(",", _clips.Keys) + ")");
                return false;
            }
            _clip = clip;
            _clipLoop = loop;
            _clipTime = 0f;
            CurrentClip = name;
            SampleCurrent();
            return true;
        }

        void SampleCurrent()
        {
            if (_clip == null || _model == null) return;
            float len = Mathf.Max(_clip.length, 0.0001f);
            float t = _clipLoop ? Mathf.Repeat(_clipTime, len) : Mathf.Min(_clipTime, len);
            _clip.SampleAnimation(_model, t);
        }

        // ExpandForDice() switches the pivot to bottom-left and moves the rect, so the
        // fighter spot is no longer the rect's anchoredPosition. Keep that offset whenever
        // the battle code places the preview at the player spot.
        Vector2 _spotOffset;
        bool _spotOffsetSet;

        public void SetAnchoredPosition(Vector2 pos)
        {
            if (Root == null) return;
            Root.anchoredPosition = _spotOffsetSet ? pos + _spotOffset : pos;
        }

        const float PreviewModelScale = 0.82f;
        // Blueprint player stands farther left than PlayerSpot's visual center.
        const float PreviewModelShiftX = -0.10f;
        // Drop the protagonist onto the blueprint ground line without moving the dice rect.
        const float PreviewModelShiftY = -0.042f;
        Vector3 _framingLook;
        bool _framingLookSet;

        void RememberFramingLook()
        {
            if (_model == null) return;
            var renderers = _model.GetComponentsInChildren<Renderer>();
            if (renderers.Length == 0) return;
            var b = renderers[0].bounds;
            for (int i = 1; i < renderers.Length; i++)
                if (renderers[i].enabled) b.Encapsulate(renderers[i].bounds);
            _framingLook = b.center;
            _framingLookSet = true;
        }

        void ApplyPreviewScale()
        {
            if (_model == null) return;
            _model.transform.localScale = Vector3.one * PreviewModelScale;
            _model.transform.localPosition = new Vector3(PreviewModelShiftX, PreviewModelShiftY, 0f);
        }

        void LateUpdate()
        {
            if (motion)
            {
                RenderBody();
                return;
            }
            if (_cam == null || _rt == null) return;
            if (_clip != null)
            {
                _clipTime += Time.deltaTime;
                // A one-shot clip (punch) returns to the combat stance when it ends.
                if (!_clipLoop && _clipTime >= _clip.length && CurrentClip != "combat_stance")
                    PlayClip("combat_stance", true);
                SampleCurrent();
            }
            ApplyFacing();
            ApplyPreviewScale();
            if (!_framed) FrameModel();
            _cam.Render();
        }


        // Turn the existing protagonist to face the enemy on the right.
        // SampleAnimation restores the clip root rotation, so this is reapplied every frame.
        const float FacingYaw = 108f;
        bool _facingLogged;

        void ApplyFacing()
        {
            if (_model == null) return;
            if (!_facingLogged)
            {
                Debug.Log("TRIPO_FACING before " + _model.transform.localEulerAngles + " rot=" + _model.transform.localRotation);
                _facingLogged = true;
            }
            _model.transform.localRotation = Quaternion.Euler(0f, FacingYaw, 0f);
        }

        void AddDicePlaque()
        {
            if (Root == null || Root.parent == null) return;
            var parent = Root.parent;
            for (int i = parent.childCount - 1; i >= 0; i--)
            {
                var child = parent.GetChild(i);
                if (child.name == "DicePlaquePointed" || child.name == "DiceBannerEarth")
                    Object.Destroy(child.gameObject);
            }
            // Extracted from grid_cells_v4. Sprite pixels match the 1280x720 UI units.
            // plaque crop origin px (535, 389): ui left -105, top -29, size 211x47.
            PlacePlate(parent, "DicePlaquePointed", "Sprites/UI/dice_plaque_pointed", -105f, -29f, 211f, 47f);
            // banner crop origin px (505, 436): ui left -135, top -76, size 280x42.
            PlacePlate(parent, "DiceBannerEarth", "Sprites/UI/dice_banner_earth", -135f, -76f, 280f, 42f);
        }

        void PlacePlate(Transform parent, string name, string resource, float uiLeft, float uiTop, float w, float h)
        {
            var tex = Resources.Load<Texture2D>(resource);
            if (tex == null)
            {
                Debug.LogError("TRIPO_PLAQUE missing " + resource);
                return;
            }
            var go = new GameObject(name, typeof(RectTransform));
            go.transform.SetParent(parent, false);
            go.transform.SetSiblingIndex(Root.GetSiblingIndex());
            var rt = go.GetComponent<RectTransform>();
            rt.anchorMin = rt.anchorMax = new Vector2(0.5f, 0.5f);
            rt.pivot = new Vector2(0f, 1f);
            rt.anchoredPosition = new Vector2(uiLeft, uiTop);
            rt.sizeDelta = new Vector2(w, h);
            var img = go.AddComponent<Image>();
            img.raycastTarget = false;
            img.sprite = Sprite.Create(tex, new Rect(0, 0, tex.width, tex.height), new Vector2(0f, 1f), 100f);
            img.color = Color.white;
            var corners = new Vector3[4];
            rt.GetWorldCorners(corners);
            Debug.Log("TRIPO_PLAQUE " + name + " left=" + uiLeft + " top=" + uiTop + " size=" + w + "x" + h + " tex=" + tex.width + "x" + tex.height
                + " rect=" + rt.rect.size + " anchored=" + rt.anchoredPosition + " lossy=" + rt.lossyScale + " parent=" + parent.name + " parentScale=" + parent.lossyScale
                + " corners=" + corners[0] + corners[1] + corners[2] + corners[3]
                + " parentIsRect=" + (parent is RectTransform) + " spriteRect=" + img.sprite.rect + " ppu=" + img.sprite.pixelsPerUnit
                + " canvasScale=" + (rt.GetComponentInParent<Canvas>() != null ? rt.GetComponentInParent<Canvas>().scaleFactor : -1f));
        }

        void OnDestroy()
        {
            if (_scenery) Destroy(_scenery);
            if (_masonry) Destroy(_masonry);
            if (_cam != null) _cam.targetTexture = null;
            if (_rt != null)
            {
                _rt.Release();
                Object.Destroy(_rt);
                _rt = null;
            }
            if (_stage != null)
            {
                Object.Destroy(_stage);
                _stage = null;
            }
        }
    }
}
