using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace Mumei.EditorTools
{
    public static class MumeiSetup
    {
        [MenuItem("無銘之途/建立 Bootstrap 場景並加入 Build")]
        public static void CreateBootstrapScene()
        {
            var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            var go = new GameObject("GameBootstrap");
            go.AddComponent<GameBootstrap>();
            System.IO.Directory.CreateDirectory("Assets/Scenes");
            EditorSceneManager.SaveScene(scene, "Assets/Scenes/Bootstrap.unity");

            var scenes = new EditorBuildSettingsScene[]
            {
                new EditorBuildSettingsScene("Assets/Scenes/Bootstrap.unity", true)
            };
            EditorBuildSettings.scenes = scenes;

            // Ensure Resources textures import as sprites
            ForceSpriteImport("Assets/Resources/Sprites");
            AssetDatabase.Refresh();
            EditorUtility.DisplayDialog("無銘之途", "Bootstrap 場景已建立。按 Play 即可玩原型。", "好");
        }

        [MenuItem("無銘之途/強制 Sprites 匯入設定")]
        public static void ForceSpritesMenu()
        {
            ForceSpriteImport("Assets/Resources/Sprites");
            ForceSpriteImport("Assets/Art");
            AssetDatabase.Refresh();
            EditorUtility.DisplayDialog("無銘之途", "已將貼圖設為 Sprite (2D)。", "好");
        }

        static void ForceSpriteImport(string folder)
        {
            if (!System.IO.Directory.Exists(folder)) return;
            var guids = AssetDatabase.FindAssets("t:Texture2D", new[] { folder });
            foreach (var g in guids)
            {
                var path = AssetDatabase.GUIDToAssetPath(g);
                var importer = AssetImporter.GetAtPath(path) as TextureImporter;
                if (importer == null) continue;
                importer.textureType = TextureImporterType.Sprite;
                importer.spriteImportMode = SpriteImportMode.Single;
                importer.mipmapEnabled = false;
                importer.filterMode = FilterMode.Bilinear;
                importer.SaveAndReimport();
            }
        }
    }
}
