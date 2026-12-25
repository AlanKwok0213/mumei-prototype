using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.SceneManagement;

namespace Mumei.EditorTools
{
    public static class MumeiSetup
    {
        public static void SmokeTest()
        {
            if (!Application.isBatchMode) throw new System.InvalidOperationException("Batch mode only");
            EditorSceneManager.OpenScene("Assets/Scenes/Bootstrap.unity");
            SessionState.SetBool("Mumei.Smoke", true);
            EditorApplication.EnterPlaymode();
        }

        [InitializeOnLoadMethod]
        static void ResumeSmokeTest()
        {
            if (!SessionState.GetBool("Mumei.Smoke", false)) return;
            EditorApplication.update += CheckScene;
        }

        static void CheckScene()
        {
            if (!EditorApplication.isPlaying || Time.frameCount < 5) return;
            EditorApplication.update -= CheckScene;
            SessionState.EraseBool("Mumei.Smoke");
            try
            {
                if (!GameBootstrap.Instance || Object.FindObjectsOfType<UnityEngine.UI.Button>().Length < 4)
                    throw new System.Exception("Bootstrap title did not initialize");
                var player = new PlayerProgress { MissingLimbs = 1 << (int)BodyPart.RightArm, Turns = 8 };
                var saved = JsonUtility.FromJson<PlayerProgress>(JsonUtility.ToJson(player));
                var combat = new CombatController();
                combat.StartCombat(saved, false, false, _ => null);
                if (!combat.Player.Missing(BodyPart.RightArm) || saved.DiceCount != 3 || saved.Turns != 8)
                    throw new System.Exception("Injury checkpoint failed");
                saved.MissingLimbs = 0;
                if (saved.DiceCount != 4) throw new System.Exception("Weapon die not restored");
                Debug.Log("Mumei Play Mode smoke passed");
                EditorApplication.Exit(0);
            }
            catch (System.Exception error)
            {
                Debug.LogException(error);
                EditorApplication.Exit(1);
            }
        }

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
