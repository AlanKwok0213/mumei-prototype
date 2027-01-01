using UnityEngine;

namespace Mumei
{
    public sealed partial class PlayerMotion
    {
        Transform[] equipmentBones;
        readonly Transform[] gear = new Transform[5];
        readonly string[] gearIds = new string[5];
        bool twoHanded, nextLeft;
        Transform supportHand, supportElbow, supportShoulder;
        Vector3 supportGrip;

        internal void DressGear(EquipmentItem main, EquipmentItem off, bool shield, bool boots, int missing)
        {
            if (!rig) return;
            twoHanded = main?.TwoHanded == true;
            if (gearIds[0] != main?.TypeId || gearIds[1] != off?.TypeId) nextLeft = false;
            if (twoHanded && !supportHand)
            {
                Transform Bone(string name) => System.Array.Find(equipmentBones, b => b.name == name);
                supportHand = Bone("Left_Hand");
                supportElbow = Bone("Left_LowerArm");
                supportShoulder = Bone("Left_UpperArm");
                supportGrip = supportHand.InverseTransformPoint(Bone("Left_MiddleProximal").position) * .8f;
            }
            Set(0, BodyPart.RightArm, "Right_Hand", main?.TypeId);
            Set(1, BodyPart.LeftArm, "Left_Hand", off?.TypeId);
            Set(2, BodyPart.LeftArm, "Left_Hand", shield ? "round_shield" : null);
            Set(3, BodyPart.RightLeg, "Right_Foot", boots ? "boots" : null);
            Set(4, BodyPart.LeftLeg, "Left_Foot", boots ? "boots" : null);

            void Set(int slot, BodyPart part, string bone, string id)
            {
                if ((missing & (1 << (int)part)) != 0) id = null;
                if (gearIds[slot] == id) return;
                if (gear[slot])
                {
                    gear[slot].gameObject.SetActive(false);
                    Destroy(gear[slot].gameObject);
                    gear[slot] = null;
                }
                gearIds[slot] = id;
                if (id == null) return;
                int index = System.Array.FindIndex(equipmentBones, b => b.name == bone);
                if (index < 0) return;
                var root = gear[slot] = new GameObject(id).transform;
                root.SetParent(equipmentBones[index], false);
                // Use the baked rest axes, independent of the clip frame when gear changes.
                var poses = Skins[(int)part].bindposes;
                var bind = poses[index];
                root.localRotation = bind.rotation;
                root.localScale = bind.lossyScale;
                if (slot == 1) root.localRotation *= Quaternion.Euler(0,180,0);
                if (slot==2) root.localRotation *= Quaternion.Euler(0,0,180);
                if (slot < 3)
                {
                    int finger = System.Array.FindIndex(equipmentBones, b => b.name == bone.Replace("Hand", "MiddleProximal"));
                    if (finger >= 0)
                        root.localPosition = bind.MultiplyPoint3x4(poses[finger].inverse.MultiplyPoint3x4(Vector3.zero)) * .8f;
                }
                string asset = id switch
                {
                    "wooden_blade" => "PracticeBlade",
                    "round_shield" => "JailerShield",
                    "boots" => "EscapeBoot",
                    _ => null
                };
                if (asset == null) { BuildGear(root, id); return; }
                var prop = Instantiate(Resources.Load<GameObject>(asset));
                var meshes = prop.GetComponentsInChildren<MeshRenderer>();
                var bounds = meshes[0].bounds;
                if (!featureMaterial) featureMaterial = new Material(Shader.Find("Mumei/InkFantasy"));
                foreach (var mesh in meshes)
                {
                    bounds.Encapsulate(mesh.bounds);
                    mesh.gameObject.layer = gameObject.layer;
                    var paint = Resources.Load<Texture2D>(asset);
                    mesh.sharedMaterial = featureMaterial;
                    var properties = new MaterialPropertyBlock();
                    properties.SetTexture("_MainTex", paint);
                    mesh.SetPropertyBlock(properties);
                }
                var pivot = new GameObject(asset + "Grip").transform;
                prop.transform.SetParent(pivot, true);
                prop.transform.position -= bounds.center;
                pivot.SetParent(root, false);
                float span = Mathf.Max(bounds.size.x, bounds.size.y, bounds.size.z);
                if (slot < 2)
                {
                    pivot.localRotation = Quaternion.Euler(-90,0,0);
                    pivot.localScale = Vector3.one * (.49f / span);
                    pivot.localPosition = Vector3.back * .18f;
                }
                else if (slot == 2)
                {
                    pivot.localRotation = Quaternion.Euler(0,0,-90);
                    pivot.localScale = Vector3.one * (.29f / span);
                    pivot.localPosition = Vector3.up * .066f + Vector3.forward * .055f;
                }
                else
                {
                    pivot.localRotation = Quaternion.Euler(0,-90,0);
                    pivot.localScale = new Vector3(.21f / bounds.size.x,
                        .17f / bounds.size.y, (slot == 4 ? -1 : 1) * .125f / bounds.size.z);
                    pivot.localPosition = new Vector3(0,.01f,-.018f);
                }
            }
        }

        void AlignGrip()
        {
            var forward = transform.parent.TransformVector(Vector3.right).normalized;
            var up = transform.parent.TransformVector(Vector3.up).normalized;
            if (gear[2])
            {
                var normal = (forward - transform.parent.TransformVector(Vector3.forward).normalized * .48f).normalized;
                gear[2].rotation = Quaternion.FromToRotation(gear[2].up, normal) * gear[2].rotation;
            }
            // Keep blades in the side-view combat plane rather than across the face or HUD.
            for (int hand = 0; hand < 2; hand++)
            {
                var blade = gear[hand];
                if (!blade) continue;
                bool attacking = move == PlayerMove.Punch && (strike == Form.Left ? hand == 1 : hand == 0);
                float pitch = hand == 1 ? -.48f : .65f;
                if (attacking) pitch = Mathf.Lerp(1.2f, -.55f, Mathf.SmoothStep(0, 1, (Time.unscaledTime - started) * 3));
                var direction = (forward + up * pitch).normalized;
                blade.rotation = Quaternion.FromToRotation(-blade.forward, direction) * blade.rotation;
            }
            if (!twoHanded || !gear[0]) return;
            var sword = gear[0];
            var target = sword.TransformPoint(Vector3.back * .085f);
            // Correct the support palm after sampling, without moving the striking arm.
            void Aim(Transform joint)
            {
                var palm = supportHand.TransformPoint(supportGrip);
                joint.rotation = Quaternion.FromToRotation(palm - joint.position, target - joint.position) * joint.rotation;
            }
            for (int i = 0; i < 8; i++)
            {
                Aim(supportElbow);
                Aim(supportShoulder);
            }
            // At full arm extension let the hilt follow the reachable palm.
            var grip = supportHand.TransformPoint(supportGrip) - sword.position;
            sword.rotation = Quaternion.FromToRotation(-sword.forward, grip) * sword.rotation;
        }

        void BuildGear(Transform root, string id)
        {
            if (!featureMaterial) featureMaterial = new Material(Shader.Find("Mumei/InkFantasy"));
            var iron = new Color(.38f,.41f,.45f);
            var dark = new Color(.13f,.08f,.06f);
            void Piece(string label, string shape, Vector3 center, Vector3 size, Color color, float pitch = 0)
            {
                var obj = new GameObject(label, typeof(MeshFilter), typeof(MeshRenderer));
                obj.layer = gameObject.layer;
                obj.transform.SetParent(root, false);
                obj.transform.localPosition = center;
                obj.transform.localRotation = Quaternion.Euler(pitch,0,0);
                var mesh = Resources.GetBuiltinResource<Mesh>(shape + ".fbx");
                obj.GetComponent<MeshFilter>().sharedMesh = mesh;
                var span = mesh.bounds.size;
                obj.transform.localScale = new Vector3(size.x/span.x,size.y/span.y,size.z/span.z);
                var renderer = obj.GetComponent<MeshRenderer>();
                renderer.sharedMaterial = featureMaterial;
                var block = new MaterialPropertyBlock();
                block.SetVector("_Pigment", color);
                block.SetFloat("_Finish", color == iron ? 3 : 1);
                block.SetFloat("_Stroke", .65f);
                renderer.SetPropertyBlock(block);
            }
            float length = id == "hero_greatsword" ? .56f : .43f;
            float guard = twoHanded ? .15f : .07f;
            Piece("Red wrap","Cylinder",twoHanded ? Vector3.back*.04f : Vector3.zero,
                new Vector3(.033f,twoHanded ? .225f : .145f,.033f),new Color(.68f,.08f,.05f),90);
            Piece("Guard","Cube",Vector3.back*guard,new Vector3(.11f,.036f,.023f),dark);
            Piece("Blade","Cube",Vector3.back*(guard+.01f+length*.5f),new Vector3(.046f,.024f,length),iron);
            Piece("Tip","Sphere",Vector3.back*(guard+.01f+length),new Vector3(.046f,.024f,.079f),iron);
        }
    }
}
