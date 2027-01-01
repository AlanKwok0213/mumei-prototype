using System.Collections.Generic;
using UnityEditor;
using UnityEngine;

namespace Mumei.EditorTools
{
    public static class AnimeParts
    {
        [MenuItem("Mumei/Rebuild six-part characters")]
        public static void Build()
        {
            BuildSet("");
            BuildSet("/Alternate");
        }

        [MenuItem("Mumei/Bake first area enemies")]
        public static void BuildEnemies() => BuildSet("", true);

        static void BuildSet(string variant, bool enemies = false)
        {
            string folder = "Assets/Resources/Characters" + variant;
            if (!AssetDatabase.IsValidFolder(folder))
                AssetDatabase.CreateFolder(System.IO.Path.GetDirectoryName(folder).Replace('\\', '/'), System.IO.Path.GetFileName(folder));
            foreach (var key in enemies ? new[] { "AnimeKeeper", "AnimeBandit" } :
                new[] { "AnimeA", "AnimeB", "AnimeC", "AnimeD", "AnimeUndead", "AnimeGiant" })
            {
                string path = "Assets/AnimeSources" + variant + "/" + key;
                var source = AssetDatabase.LoadAssetAtPath<GameObject>(path + ".fbx");
                var model = Object.Instantiate(source);
                var root = new GameObject(key);
                try
                {
                    model.transform.Rotate(Vector3.up, -90, Space.World);
                    var filters = model.GetComponentsInChildren<MeshFilter>();
                    if (filters.Length != 1) throw new System.Exception(key + ": expected one mesh");
                    var filter = filters[0];
                    var mesh = filter.sharedMesh;
                    var vertices = mesh.vertices;
                    var normals = mesh.normals;
                    var uv = mesh.uv;
                    var bounds = new Bounds(filter.transform.TransformPoint(vertices[0]), Vector3.zero);
                    for (int i = 0; i < vertices.Length; i++)
                    {
                        vertices[i] = filter.transform.TransformPoint(vertices[i]);
                        normals[i] = filter.transform.TransformDirection(normals[i]);
                        bounds.Encapsulate(vertices[i]);
                    }
                    string prefix = folder + "/" + key;
                    var material = AssetDatabase.LoadAssetAtPath<Material>(prefix + ".mat");
                    if (!material)
                    {
                        material = new Material(Shader.Find("Mumei/InkFantasy"));
                        AssetDatabase.CreateAsset(material, prefix + ".mat");
                    }
                    material.mainTexture = AssetDatabase.LoadAssetAtPath<Texture2D>(path + ".jpg");
                    if (!material.mainTexture) throw new System.Exception(key + ": missing texture");
                    EditorUtility.SetDirty(material);
                    var groups = new List<int>[FighterActor.PartCount];
                    for (int i = 0; i < groups.Length; i++) groups[i] = new List<int>();
                    var triangles = mesh.triangles;
                    for (int i = 0; i < triangles.Length; i += 3)
                    {
                        var center = (vertices[triangles[i]] + vertices[triangles[i+1]] + vertices[triangles[i+2]]) / 3;
                        var part = Region((center.x - bounds.center.x) / bounds.size.y,
                            (center.y - bounds.min.y) / bounds.size.y, key, variant.Length != 0);
                        for (int j = 0; j < 3; j++) groups[(int)part].Add(triangles[i+j]);
                    }
                    for (int i = 0; i < groups.Length; i++)
                    {
                        string name = ((BodyPart)i).ToString();
                        var indices = groups[i];
                        if (indices.Count == 0) throw new System.Exception(key + ": empty " + name);
                        var ids = new Dictionary<int,int>();
                        var positions = new List<Vector3>();
                        var directions = new List<Vector3>();
                        var coords = new List<Vector2>();
                        for (int j = 0; j < indices.Count; j++)
                        {
                            int id = indices[j];
                            if (!ids.ContainsKey(id))
                            {
                                ids.Add(id, positions.Count);
                                positions.Add(vertices[id]);
                                directions.Add(normals[id]);
                                coords.Add(uv[id]);
                            }
                            indices[j] = ids[id];
                        }
                        string asset = prefix + "_" + name + ".asset";
                        var piece = AssetDatabase.LoadAssetAtPath<Mesh>(asset);
                        if (!piece)
                        {
                            piece = new Mesh { name = name };
                            AssetDatabase.CreateAsset(piece, asset);
                        }
                        piece.Clear();
                        piece.SetVertices(positions);
                        piece.SetNormals(directions);
                        piece.SetUVs(0, coords);
                        piece.SetTriangles(indices, 0);
                        EditorUtility.SetDirty(piece);
                        var child = new GameObject(name);
                        child.transform.SetParent(root.transform, false);
                        child.AddComponent<MeshFilter>().sharedMesh = piece;
                        child.AddComponent<MeshRenderer>().sharedMaterial = material;
                    }
                    var prefab = PrefabUtility.SaveAsPrefabAsset(root, prefix + ".prefab");
                    int count = 0;
                    foreach (var part in prefab.GetComponentsInChildren<MeshFilter>())
                        count += part.sharedMesh.triangles.Length;
                    if (count != triangles.Length || prefab.transform.childCount != 6)
                        throw new System.Exception(key + ": incomplete split");
                    Debug.Log($"Split {key}: {count/3} faces, {bounds.size}");
                }
                finally
                {
                    Object.DestroyImmediate(root);
                    Object.DestroyImmediate(model);
                }
            }
            AssetDatabase.SaveAssets();
            TripoWeights.BakeSet(enemies);
        }

        static BodyPart Region(float x, float y, string key, bool alternate)
        {
            bool giant = key == "AnimeGiant";
            bool skeleton = !alternate && key == "AnimeUndead";
            float neck = alternate ? (giant ? .875f : .855f) : (skeleton ? .765f : giant ? .855f : .845f);
            if (y > neck) return BodyPart.Head;
            // Facing the camera, the character's left is screen right.
            float shoulder = giant ? .155f : !alternate && key == "AnimeC" ? .12f : .095f;
            if (y > .30f && Mathf.Abs(x) > shoulder + Mathf.Clamp(.72f - y, 0, .25f) * .24f)
                return x > 0 ? BodyPart.LeftArm : BodyPart.RightArm;
            if (y < .46f) return x > 0 ? BodyPart.LeftLeg : BodyPart.RightLeg;
            return BodyPart.Torso;
        }
    }
}
