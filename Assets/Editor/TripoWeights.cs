using UnityEditor;
using UnityEngine;
using System.Linq;

namespace Mumei
{
    public static class TripoWeights
    {
        [MenuItem("Mumei/Bake Tripo player weights")]
        public static void Bake()
        {
            var rig = Resources.Load<GameObject>("PlayerRig");
            var skin = rig.GetComponentInChildren<SkinnedMeshRenderer>();
            var align = Matrix4x4.Rotate(Quaternion.Euler(0,-90,0)) * rig.transform.worldToLocalMatrix;
            var meshToPlayer = align * skin.transform.localToWorldMatrix;
            var vertices = skin.sharedMesh.vertices.Select(v => meshToPlayer.MultiplyPoint3x4(v)).ToArray();
            var weights = skin.sharedMesh.boneWeights;
            // The imported transforms are already posed. Keep the FBX rest matrices in player space.
            var playerToMesh = meshToPlayer.inverse;
            var poses = skin.sharedMesh.bindposes.Select(pose => pose * playerToMesh).ToArray();
            foreach (BodyPart part in System.Enum.GetValues(typeof(BodyPart)))
            {
                var mesh = Resources.Load<Mesh>("Characters/AnimeA_" + part);
                var output = Object.Instantiate(mesh);
                output.bindposes = poses;
                output.boneWeights = mesh.vertices.Select(v =>
                {
                    int best = 0;
                    float min = float.MaxValue;
                    for (int i=0; i<vertices.Length; i++)
                    {
                        float d = (vertices[i]-v).sqrMagnitude;
                        if (d < min) { min = d; best = i; }
                    }
                    return weights[best];
                }).ToArray();
                AssetDatabase.CreateAsset(output, "Assets/Resources/RigA_" + part + ".asset");
            }
            AssetDatabase.SaveAssets();
        }
    }
}
