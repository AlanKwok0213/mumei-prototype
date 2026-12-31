using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.UI;
using System.IO;
using System.Reflection;
using System.Collections;

namespace Mumei.EditorTools
{
    public static class TripoBattleCapture
    {
        const BindingFlags F = BindingFlags.Instance | BindingFlags.NonPublic | BindingFlags.Public;
        static string OutDir => System.Environment.GetEnvironmentVariable("TRIPO_OUT")
            ?? "/workspace/tripo_replace_1523";

        public static void Run()
        {
            if (!Application.isBatchMode) throw new System.InvalidOperationException("Batch mode only");
            Directory.CreateDirectory(OutDir);
            // Ensure FBX + textures are imported before playmode.
            AssetDatabase.ImportAsset("Assets/Resources/Models/TripoProtagonist.fbx", ImportAssetOptions.ForceUpdate);
            AssetDatabase.Refresh(ImportAssetOptions.ForceUpdate);
            EditorSceneManager.OpenScene("Assets/Scenes/Bootstrap.unity");
            SessionState.SetBool("Mumei.TripoBattleCapture", true);
            // Preview on for this capture.
            PlayerPrefs.SetInt(TripoProtagonistPreview.PrefKey, 1);
            PlayerPrefs.Save();
            EditorApplication.EnterPlaymode();
        }

        [InitializeOnLoadMethod]
        static void Resume()
        {
            if (!SessionState.GetBool("Mumei.TripoBattleCapture", false)) return;
            EditorApplication.update += Check;
        }

        static void Check()
        {
            if (!EditorApplication.isPlaying || Time.frameCount < 12) return;
            EditorApplication.update -= Check;
            SessionState.EraseBool("Mumei.TripoBattleCapture");
            try
            {
                var g = GameBootstrap.Instance;
                if (g == null) throw new System.Exception("No GameBootstrap");
                g.StartCoroutine(Sequence(g));
            }
            catch (System.Exception e)
            {
                Debug.LogException(e);
                EditorApplication.Exit(1);
            }
        }

        static object Get(object o, string name) => o.GetType().GetField(name, F)?.GetValue(o);
        static void Call(object o, string name, params object[] args)
        {
            var m = o.GetType().GetMethod(name, F);
            if (m == null) throw new System.Exception("Missing method " + name);
            m.Invoke(o, args);
        }

        static void Shot(string path)
        {
            var camera = Camera.main;
            if (camera == null) throw new System.Exception("No Camera.main");
            var canvas = Object.FindObjectOfType<Canvas>();
            if (canvas == null) throw new System.Exception("No Canvas");

            var prevMode = canvas.renderMode;
            var prevCam = canvas.worldCamera;
            var prevClear = camera.clearFlags;
            var prevBg = camera.backgroundColor;
            var prevCulling = camera.cullingMask;
            var target = RenderTexture.GetTemporary(1920, 1080, 24, RenderTextureFormat.ARGB32);
            var previous = RenderTexture.active;
            var pixels = new Texture2D(1920, 1080, TextureFormat.RGB24, false);
            try
            {
                camera.clearFlags = CameraClearFlags.SolidColor;
                camera.backgroundColor = new Color(0.15f, 0.12f, 0.18f, 1f);
                camera.cullingMask = ~0;
                camera.targetTexture = target;
                canvas.renderMode = RenderMode.ScreenSpaceCamera;
                canvas.worldCamera = camera;
                canvas.planeDistance = 1f;
                Canvas.ForceUpdateCanvases();
                // Force Tripo preview cameras to draw into their RTs before the UI blit.
                foreach (var p in Object.FindObjectsOfType<TripoProtagonistPreview>())
                {
                    var camField = typeof(TripoProtagonistPreview).GetField("_cam", F);
                    var cam = camField?.GetValue(p) as Camera;
                    if (cam != null) cam.Render();
                }
                camera.Render();
                RenderTexture.active = target;
                pixels.ReadPixels(new Rect(0, 0, 1920, 1080), 0, 0);
                pixels.Apply();
                var bytes = pixels.EncodeToPNG();
                File.WriteAllBytes(path, bytes);
                Debug.Log("TRIPO_SHOT " + path + " bytes=" + bytes.Length);
            }
            finally
            {
                canvas.renderMode = prevMode;
                canvas.worldCamera = prevCam;
                camera.clearFlags = prevClear;
                camera.backgroundColor = prevBg;
                camera.cullingMask = prevCulling;
                camera.targetTexture = null;
                RenderTexture.active = previous;
                RenderTexture.ReleaseTemporary(target);
                Object.Destroy(pixels);
            }
        }

        static IEnumerator Sequence(GameBootstrap g)
        {
            yield return null;
            yield return null;
            TripoProtagonistPreview.IsEnabled = true;
            Call(g, "StartCombat", false, false, "bg_ruins");
            for (int i = 0; i < 60; i++) yield return null;

            string path = Path.Combine(OutDir, "battle_tripo_protagonist.png");
            Shot(path);
            yield return null;

            // Extra checks: each imported clip sampled on the model, plus the start screen.
            var preview = Object.FindObjectOfType<TripoProtagonistPreview>();
            if (preview != null)
            {
                foreach (var clip in new[] { "punch", "run", "standing_relax", "combat_stance" })
                {
                    bool played = preview.PlayClip(clip, clip != "punch");
                    for (int i = 0; i < 8; i++) yield return null;
                    string cp = Path.Combine(OutDir, "clip_" + clip + ".png");
                    Shot(cp);
                    Debug.Log("TRIPO_CLIP " + clip + " played=" + played + " current=" + preview.CurrentClip);
                    yield return null;
                }
            }
            Call(g, "ShowTitle");
            for (int i = 0; i < 30; i++) yield return null;
            Shot(Path.Combine(OutDir, "start_screen.png"));
            yield return null;

            bool ok = File.Exists(path) && new FileInfo(path).Length > 80000;
            Debug.Log("TRIPO_CAPTURE_OK " + path + " exists=" + File.Exists(path)
                + " bytes=" + (File.Exists(path) ? new FileInfo(path).Length : 0) + " ok=" + ok
                + " previewEnabled=" + TripoProtagonistPreview.IsEnabled);
            EditorApplication.Exit(ok ? 0 : 2);
        }

        [MenuItem("Mumei/Tripo/Enable Protagonist Preview")]
        static void EnablePreview() { TripoProtagonistPreview.IsEnabled = true; Debug.Log("Tripo preview ON"); }

        [MenuItem("Mumei/Tripo/Disable Protagonist Preview (restore paper doll)")]
        static void DisablePreview() { TripoProtagonistPreview.IsEnabled = false; Debug.Log("Tripo preview OFF — paper doll restored on next combat"); }
    }
}
