using UnityEngine;

namespace Mumei
{
    public enum PlayerMove { Idle, Running, Punch, MuayThai, Jump, CombatIdle }

    public sealed partial class PlayerMotion : MonoBehaviour
    {
        readonly Transform[] joints = new Transform[6];
        readonly Transform[] bends = new Transform[6];
        readonly Mesh[] meshes = new Mesh[6];
        PlayerMove rest, move;
        float started;
        GameObject rig;
        Transform hips, skull;
        readonly AnimationClip[] clips = new AnimationClip[5];
        AnimationClip swordCut;
        AnimationClip forms;
        enum Form { Greatsword, Right, Left, Block, Counter }
        Form? strike;

        internal void Strike(bool counter)
        {
            Play(PlayerMove.Punch);
            if (!gear[0]) return;
            if (twoHanded) strike = Form.Greatsword;
            else if (gear[1])
            {
                strike = nextLeft ? Form.Left : Form.Right;
                nextLeft = !nextLeft;
            }
            else if (counter && gear[2]) strike = Form.Counter;
        }
        Transform features;
        Material featureMaterial;
        (int, int, int, bool, string)? appearance;

        public void DressHead(PlayerProgress player)
        {
            var next = (player.Hair, player.Beard, player.Scar, player.ShadowMask, player.Helmet?.Id);
            if (appearance == next) return;
            appearance = next;
            if (features)
            {
                features.gameObject.SetActive(false);
                Destroy(features.gameObject);
            }
            var head = transform.Find("Head");
            features = new GameObject("Features").transform;
            features.SetParent(head, false);
            var bounds = head.GetComponent<MeshFilter>().sharedMesh.bounds;
            features.localPosition = new Vector3(bounds.center.x, bounds.max.y - .075f, bounds.center.z);
            features.localScale = new Vector3(.052f,.075f,.059f);
            if (skull)
            {
                var skin = head.GetComponentInChildren<SkinnedMeshRenderer>(true);
                var bind = skin.sharedMesh.bindposes[System.Array.IndexOf(skin.bones, skull)];
                features.SetParent(skull, false);
                features.localPosition = bind.MultiplyPoint3x4(features.localPosition);
                features.localRotation = bind.rotation;
                features.localScale = Vector3.Scale(features.localScale, bind.lossyScale);
            }
            if (!featureMaterial) featureMaterial = new Material(Shader.Find("Mumei/InkFantasy"));
            void Detail(string label, Vector3 pos, Vector3 size, Color color, float tilt = 0, int finish = 1)
            {
                var obj = new GameObject(label, typeof(MeshFilter), typeof(MeshRenderer));
                obj.GetComponent<MeshFilter>().sharedMesh = Resources.GetBuiltinResource<Mesh>("Sphere.fbx");
                obj.name = label;
                obj.layer = gameObject.layer;
                obj.transform.SetParent(features, false);
                obj.transform.localPosition = pos;
                obj.transform.localScale = Vector3.Scale(size, new Vector3(.5f,.5f,.5f)) / Resources.GetBuiltinResource<Mesh>("Sphere.fbx").bounds.extents.x;
                obj.transform.localRotation = Quaternion.Euler(0,0,tilt);
                var renderer = obj.GetComponent<Renderer>();
                renderer.sharedMaterial = featureMaterial;
                var block = new MaterialPropertyBlock();
                block.SetVector("_Pigment",color);
                block.SetFloat("_Finish",finish);
                block.SetFloat("_Stroke",.65f);
                renderer.SetPropertyBlock(block);
            }
            bool helmet = player.Helmet?.IsHelmet == true;
            if (helmet)
            {
                bool cloth = player.Helmet.Id == "peasant_hood";
                var steel = player.Helmet.Id == "hero_helm" ? new Color(.62f,.69f,.78f) : new Color(.32f,.37f,.45f);
                Detail("Crown",new Vector3(0,.53f,.08f),new Vector3(2.18f,1.48f,2.32f),
                    cloth ? new Color(.42f,.31f,.23f) : steel, finish: cloth ? 1 : 3);
                if (!cloth)
                    Detail("BronzeBand",new Vector3(0,.21f,.04f),new Vector3(2.22f,.22f,2.4f),new Color(.76f,.51f,.25f),finish:3);
            }
            if (player.ShadowMask)
            {
                Detail("Mask",new Vector3(0,0,-.54f),new Vector3(1.85f,1.86f,1.22f),new Color(.07f,.06f,.09f));
                for (int s=-1;s<=1;s+=2)
                    Detail("Eye",new Vector3(.33f*s,-.03f,-1.12f),new Vector3(.33f,.115f,.12f),Color.white,12*s);
                return;
            }
            var brown = new Color(.19f,.105f,.08f);
            if (player.Hair > 0 && !helmet)
            {
                Detail("Hair",new Vector3(0,.58f,.06f),new Vector3(2.04f,1.24f,2.2f),brown,finish:2);
                if (player.Hair == 1)
                    for (int i=-2;i<=2;i++)
                        Detail("Fringe",new Vector3(i*.3f,.48f,-.74f+.07f*i*i),new Vector3(.48f,.94f,.52f),brown,25+i*6,2);
                else if (player.Hair == 2)
                    Detail("Bun",new Vector3(0,1,.58f),Vector3.one*.89f,brown,finish:2);
                else Detail("Mane",new Vector3(0,-.34f,.64f),new Vector3(1.88f,2.65f,1.05f),brown,finish:2);
            }
            if (player.Beard > 0)
                Detail("Beard",new Vector3(0,-.66f,-.66f),new Vector3(player.Beard==3?.46f:1.14f,.12f*player.Beard+.14f,.57f),brown);
            if (player.Scar > 0)
                Detail("Scar",new Vector3(.43f,player.Scar==2?0:-.32f,-.83f),new Vector3(.07f,player.Scar==2?.65f:.32f,.15f),new Color(.54f,.18f,.13f),player.Scar==3?-48:27);
        }
        public PlayerMove Current => move;

        public void Play(PlayerMove action)
        {
            strike = null;
            if (action != PlayerMove.Punch && action != PlayerMove.Jump) rest = action;
            move = action;
            started = Time.unscaledTime;
        }

        Transform Joint(string id, Transform parent, Vector3 position)
        {
            var bone = new GameObject(id).transform;
            bone.SetParent(parent, false);
            bone.position = transform.TransformPoint(position);
            return bone;
        }

        public void Bind()
        {
            if (rig) return;
            if (Skins != null && Skins.Length == 6)
            {
                BindTripo();
                return;
            }
            foreach (BodyPart part in System.Enum.GetValues(typeof(BodyPart)))
            {
                int i = (int)part;
                var piece = transform.Find(part.ToString());
                var filter = piece.GetComponent<MeshFilter>();
                var original = piece.GetComponent<MeshRenderer>();
                bool arm = part == BodyPart.LeftArm || part == BodyPart.RightArm;
                bool leg = part == BodyPart.LeftLeg || part == BodyPart.RightLeg;
                float sign = part == BodyPart.LeftArm || part == BodyPart.LeftLeg ? 1 : -1;
                var bounds = filter.sharedMesh.bounds;
                float x = sign > 0 ? bounds.min.x : bounds.max.x;
                if (!arm) x = 0;
                if (arm) x = sign * (Mathf.Abs(x) + .012f);
                if (leg) x = sign * .057f;
                var pivot = new Vector3(x, arm ? .77f : leg ? .46f : part == BodyPart.Head ? .85f : .46f, 0);
                joints[i] = Joint(part + "Joint", transform, pivot);
                var mid = new Vector3(bounds.center.x, arm ? bounds.center.y + .025f : .255f, 0);
                bends[i] = Joint(part + "Bend", joints[i], mid);
                var mesh = meshes[i] = Instantiate(filter.sharedMesh);
                var vertices = mesh.vertices;
                var weights = new BoneWeight[vertices.Length];
                for (int v = 0; v < vertices.Length; v++)
                {
                    float y = vertices[v].y;
                    float lower = arm || leg ? Mathf.InverseLerp(mid.y + .04f, mid.y - .04f, y) : 0;
                    float anchor = arm ? Mathf.InverseLerp(.06f, 0, Mathf.Abs(vertices[v].x - x))
                        : leg ? Mathf.InverseLerp(.39f, .48f, y) : 1;
                    int a = anchor > .5f ? 0 : 1;
                    float w = Mathf.Max(anchor, 1-anchor) * (1-lower);
                    float other = Mathf.Min(anchor, 1-anchor) * (1-lower);
                    weights[v] = new BoneWeight {
                        boneIndex0 = lower > w ? 2 : a, weight0 = Mathf.Max(lower,w),
                        boneIndex1 = lower > w ? a : lower > other ? 2 : 1-a, weight1 = Mathf.Max(Mathf.Min(lower,w),other),
                        boneIndex2 = lower > other ? 1-a : 2, weight2 = Mathf.Min(lower,other) };
                }
                var bones = new[] { transform, joints[i], bends[i] };
                mesh.bindposes = System.Array.ConvertAll(bones, b => b.worldToLocalMatrix * piece.localToWorldMatrix);
                mesh.boneWeights = weights;
                original.enabled = false;
                var skin = new GameObject(part + "Skin").AddComponent<SkinnedMeshRenderer>();
                skin.transform.SetParent(piece, false);
                skin.sharedMaterial = original.sharedMaterial;
                skin.bones = bones;
                skin.quality = SkinQuality.Bone4;
                skin.rootBone = transform;
                skin.sharedMesh = mesh;
                skin.localBounds = new Bounds(Vector3.up * .5f, Vector3.one * 2);
                skin.updateWhenOffscreen = true;
            }
        }

        public Mesh[] Skins;

        void Awake() => Bind();
        void LateUpdate() => Sample();

        void BindTripo()
        {
            rig = Instantiate(Resources.Load<GameObject>("PlayerRig"), transform, false);
            rig.GetComponent<Animation>().enabled = false;
            swordCut = Resources.LoadAll<AnimationClip>("SwordCut")[0];
            forms = Resources.LoadAll<AnimationClip>("WeaponForms")[0];
            foreach (var clip in Resources.LoadAll<AnimationClip>("PlayerRig"))
                clips[(int)System.Enum.Parse(typeof(PlayerMove), clip.name)] = clip;
            var source = rig.GetComponentInChildren<SkinnedMeshRenderer>();
            source.enabled = false;
            var bones = source.bones;
            equipmentBones = bones;
            hips = System.Array.Find(bones, b => b.name == "Hips");
            skull = System.Array.Find(bones, b => b.name == "Head");
            foreach (BodyPart part in System.Enum.GetValues(typeof(BodyPart)))
            {
                var piece = transform.Find(part.ToString());
                var original = piece.GetComponent<MeshRenderer>();
                original.enabled = false;
                var child = new GameObject("TripoSkin");
                child.transform.SetParent(piece, false);
                var skin = child.AddComponent<SkinnedMeshRenderer>();
                skin.sharedMesh = Skins[(int)part];
                skin.sharedMaterial = original.sharedMaterial;
                skin.bones = bones;
                skin.rootBone = hips;
                skin.updateWhenOffscreen = true;
            }
        }

        internal void SetExchangeTime(float elapsed) => started = Time.unscaledTime - elapsed;

        public void Sample()
        {
            float t = Time.unscaledTime - started;
            if ((move == PlayerMove.Punch && t >= .5f) || (move == PlayerMove.Jump && t >= .72f))
                Play(rest);
            bool run = move == PlayerMove.Running;
            bool combatIdle = move == PlayerMove.CombatIdle;
            bool guard = combatIdle || move == PlayerMove.MuayThai || move == PlayerMove.Punch;
            if (rig)
            {
                var clip = clips[(int)(combatIdle ? PlayerMove.MuayThai : move)];
                if (move == PlayerMove.Punch && gear[0]) clip = swordCut;
                float elapsed = Time.unscaledTime - started;
                float time = move == PlayerMove.Punch ? elapsed * 2.5f :
                    move == PlayerMove.Jump ? elapsed * 2.2f :
                    combatIdle ? .66f + .07f * Mathf.Sin(elapsed * 3f) :
                    run ? 1 + elapsed % 2 : guard ? .5f + elapsed % 3 : elapsed % 3;
                rig.transform.localPosition = Vector3.zero;
                var form = strike;
                float phase = Mathf.Clamp01(elapsed * 2);
                if (combatIdle)
                {
                    if (twoHanded) form = Form.Greatsword;
                    else if (gear[1]) form = Form.Right;
                    else if (gear[2]) form = Form.Block;
                    phase = gear[2] ? .75f : .08f;
                }
                else if (move == PlayerMove.MuayThai && gear[2]) form = Form.Block;
                // The Tripo take contains five equal two-second segments.
                if (form.HasValue) forms.SampleAnimation(rig, forms.length * ((int)form.Value + phase) / 5f);
                else clip.SampleAnimation(rig, clip == swordCut ? phase * clip.length : time);
                var offset = transform.InverseTransformPoint(hips.position);
                rig.transform.localPosition -= new Vector3(offset.x, Mathf.Max(0, offset.y - .57f) * .65f, offset.z);
                transform.localRotation = Quaternion.Euler(0, combatIdle ? -138 : guard || run ? -150 : -90, 0);
                if (guard) AlignGrip();
                return;
            }
            float wave = Mathf.Sin(Time.unscaledTime * (run ? 13f : guard ? 5f : 2.5f));
            float punch = move == PlayerMove.Punch ? Mathf.Pow(Mathf.Sin(t * Mathf.PI / .5f), 3) : 0;
            float jump = move == PlayerMove.Jump ? Mathf.Sin(t * Mathf.PI / .72f) : 0;
            float rise = run ? .035f * Mathf.Abs(wave) : guard ? .009f * wave : .003f * wave;
            transform.localPosition = new Vector3(.04f * punch, -.59f + rise + .16f * jump, 3);
            transform.localRotation = Quaternion.Euler(0, (guard || run ? -63 : 0) - 13 * punch, 0);
            for (int side = -1; side <= 1; side += 2)
            {
                int arm = (int)(side > 0 ? BodyPart.LeftArm : BodyPart.RightArm);
                int leg = (int)(side > 0 ? BodyPart.LeftLeg : BodyPart.RightLeg);
                float reach = side > 0 ? punch : 0;
                float swing = run ? side * wave * 48 : combatIdle ? 59 + side * 9 + wave * 2 : guard ? 52 + side * 6 + wave * 3 : wave * 3;
                joints[arm].localRotation = Quaternion.Euler(Mathf.Lerp(swing, 91, reach) + jump * 65, 0, -side * (24 + jump * -22));
                bends[arm].localRotation = Quaternion.Euler((guard ? 119 : run ? 80 : 10) * (1-reach), 0, 0);
                joints[leg].localRotation = Quaternion.Euler(run ? 16 - side * wave * 42 : guard ? 12 + side * 19 : jump * 55, 0, side * (guard ? 6 : 0));
                bends[leg].localRotation = Quaternion.Euler(run ? -48 - 36 * side * wave : guard ? -22 : -jump * 80, 0, 0);
            }
        }

        void OnDestroy()
        {
            foreach (var mesh in meshes) if (mesh) Destroy(mesh);
            if (featureMaterial) Destroy(featureMaterial);
        }
    }
}
