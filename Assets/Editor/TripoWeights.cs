using UnityEditor;
using UnityEngine;
using System.Linq;

namespace Mumei
{
    public static class TripoWeights
    {
        [MenuItem("Mumei/Bake Tripo player weights")]
        public static void Bake() => BakeSet(false);

        public static void BakeSet(bool enemies)
        {
            var rig = Resources.Load<GameObject>("PlayerRig");
            var skin = rig.GetComponentInChildren<SkinnedMeshRenderer>();
            var align = Matrix4x4.Rotate(Quaternion.Euler(0,-90,0)) * rig.transform.worldToLocalMatrix;
            var meshToPlayer = align * skin.transform.localToWorldMatrix;
            var vertices = skin.sharedMesh.vertices.Select(v => meshToPlayer.MultiplyPoint3x4(v)).ToArray();
            var weights = skin.sharedMesh.boneWeights;
            var bones = skin.bones;
            // The imported transforms are already posed. Keep the FBX rest matrices in player space.
            var playerToMesh = meshToPlayer.inverse;
            var poses = skin.sharedMesh.bindposes.Select(pose => pose * playerToMesh).ToArray();
            foreach (string folder in enemies ? new[] { "" } : new[] { "", "Alternate/" })
            foreach (string key in enemies ? new[] { "AnimeKeeper", "AnimeBandit" } :
                new[] { "AnimeA", "AnimeB", "AnimeC", "AnimeD", "AnimeUndead", "AnimeGiant" })
            {
                string path = "Characters/" + folder + key;
                string prefix = folder == "" ? "Rig" + key.Substring(5) : "RigAlt" + key.Substring(5);
                var prefabPath = "Assets/Resources/" + path + ".prefab";
                using (var scope = new PrefabUtility.EditPrefabContentsScope(prefabPath))
                {
                    var root = scope.prefabContentsRoot;
                    var motion = root.GetComponent<PlayerMotion>() ?? root.AddComponent<PlayerMotion>();
                    motion.Skins = new Mesh[6];
                    foreach (BodyPart part in System.Enum.GetValues(typeof(BodyPart)))
                        motion.Skins[(int)part] = Transfer(path, prefix, part);
                }
            }
            AssetDatabase.SaveAssets();

            Mesh Transfer(string path, string prefix, BodyPart part)
            {
                var mesh = Resources.Load<Mesh>(path + "_" + part);
                var target = mesh.bounds;
                var reference = Resources.Load<Mesh>("Characters/AnimeA_" + part).bounds;
                var output = Object.Instantiate(mesh);
                output.bindposes = poses;
                var positions = mesh.vertices;
                var armBounds = Resources.Load<Mesh>(path + "_LeftArm").bounds;
                var extraLength = Mathf.Max(0, .44f - armBounds.min.y);
                var width = armBounds.max.x;
                bool arm = part == BodyPart.LeftArm || part == BodyPart.RightArm;
                string side = part == BodyPart.LeftArm ? "Left_" : "Right_";
                int forearm = System.Array.FindIndex(bones,b => b.name == side+"LowerArm");
                int wrist = System.Array.FindIndex(bones,b => b.name == side+"Hand");
                int shoulder = System.Array.FindIndex(bones,b => b.name == side+"UpperArm");
                if (arm && path != "Characters/AnimeA")
                {
                    for (int j = 0; j < positions.Length; j++)
                    {
                        var point = positions[j];
                        float reach = Mathf.InverseLerp(.77f,armBounds.min.y,point.y);
                        point.y += extraLength * reach;
                        point.x -= Mathf.Sign(point.x) * (width-.255f) * reach;
                        point.z -= (armBounds.center.z-.015f) * reach;
                        positions[j] = point;
                    }
                    output.vertices = positions;
                    output.RecalculateBounds();
                }
                output.boneWeights = positions.Select(v =>
                {
                    if (arm && v.y < (path == "Characters/AnimeA" ? .555f : .735f))
                    {
                        float hand = Mathf.SmoothStep(0,1,Mathf.InverseLerp(.57f,.515f,v.y));
                        float upper = Mathf.SmoothStep(0,1,Mathf.InverseLerp(.615f,.685f,v.y));
                        int other = hand > 0 ? wrist : shoulder;
                        float w = hand + upper;
                        return new BoneWeight { boneIndex0 = w > .5f ? other : forearm, boneIndex1 = w > .5f ? forearm : other,
                            weight0 = Mathf.Max(w,1-w), weight1 = Mathf.Min(w,1-w) };
                    }
                    // Match the same relative joint heights and widths on different builds.
                    var local = v - target.center;
                    var mapped = reference.center + Vector3.Scale(local, new Vector3(
                        reference.size.x / target.size.x, reference.size.y / target.size.y,
                        reference.size.z / target.size.z));
                    float blend = part == BodyPart.Head ? Mathf.InverseLerp(.85f,.91f,v.y) :
                        part == BodyPart.LeftArm || part == BodyPart.RightArm ?
                        0 : Mathf.InverseLerp(.46f,.35f,v.y);
                    v = Vector3.Lerp(v, mapped, blend);
                    int best = 0;
                    float min = float.MaxValue;
                    for (int i=0; i<vertices.Length; i++)
                    {
                        float d = (vertices[i]-v).sqrMagnitude;
                        if (d < min) { min = d; best = i; }
                    }
                    return weights[best];
                }).ToArray();
                if (arm)
                {
                    // Curl in bind space after weighting so every clip keeps the same grip.
                    float sign = part == BodyPart.LeftArm ? 1 : -1;
                    float length = .54f - positions.Min(p => p.y);
                    var normals = mesh.normals;
                    for (int j = 0; j < positions.Length; j++)
                    {
                        var p = positions[j];
                        float t = Mathf.InverseLerp(.54f,.54f-length,p.y);
                        if (t <= 0) continue;
                        float curl = Mathf.InverseLerp(.38f,1,t);
                        float angle = curl * 4.55f;
                        float radius = length * .14f;
                        float depth = Mathf.Clamp(sign*p.x - (.211f + .036f*t),-.009f,.009f);
                        float x = .225f - radius + (radius+depth)*Mathf.Cos(angle);
                        float y = .54f - length*Mathf.Min(t,.38f) - (radius+depth)*Mathf.Sin(angle);
                        float blend = Mathf.SmoothStep(0,1,t/.38f);
                        positions[j] = Vector3.Lerp(p,new Vector3(sign*x,y,.018f+(p.z-.018f)*.62f),blend);
                        normals[j] = Quaternion.AngleAxis(-sign*angle*Mathf.Rad2Deg,Vector3.forward)*normals[j];
                    }
                    output.vertices = positions;
                    output.normals = normals;
                    output.RecalculateBounds();
                }
                string file = "Assets/Resources/" + prefix + "_" + part + ".asset";
                var existing = AssetDatabase.LoadAssetAtPath<Mesh>(file);
                if (!existing) { AssetDatabase.CreateAsset(output, file); return output; }
                EditorUtility.CopySerialized(output, existing);
                Object.DestroyImmediate(output);
                return existing;
            }
        }
    }
}
