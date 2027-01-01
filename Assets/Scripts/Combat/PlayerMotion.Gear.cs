using UnityEngine;

namespace Mumei
{
    public sealed partial class PlayerMotion
    {
        Transform[] equipmentBones;
        readonly Transform[] gear = new Transform[5];
        readonly string[] gearIds = new string[5];

        internal void DressGear(EquipmentItem main, EquipmentItem off, bool shield, bool boots, int missing)
        {
            if (!rig) return;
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
            Piece("Red wrap","Cylinder",Vector3.zero,new Vector3(.033f,.145f,.033f),new Color(.68f,.08f,.05f),90);
            Piece("Guard","Cube",Vector3.back*.07f,new Vector3(.11f,.036f,.023f),dark);
            Piece("Blade","Cube",Vector3.back*(.08f+length*.5f),new Vector3(.046f,.024f,length),iron);
            Piece("Tip","Sphere",Vector3.back*(.08f+length),new Vector3(.046f,.024f,.079f),iron);
        }
    }
}
