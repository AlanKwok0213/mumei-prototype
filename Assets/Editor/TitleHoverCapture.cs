using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.UI;
using UnityEngine.EventSystems;
using System.IO;
using System.Collections;
using System.Linq;

namespace Mumei.EditorTools
{
    public static class TitleHoverCapture
    {
        static string OutDir => System.Environment.GetEnvironmentVariable("TITLE_OUT")
            ?? "/workspace/title-hover/shots";

        public static void Run()
        {
            if (!Application.isBatchMode) throw new System.InvalidOperationException("Batch mode only");
            Directory.CreateDirectory(OutDir);
            AssetDatabase.Refresh(ImportAssetOptions.ForceUpdate);
            EditorSceneManager.OpenScene("Assets/Scenes/Bootstrap.unity");
            SessionState.SetBool("Mumei.TitleHoverCapture", true);
            EditorApplication.EnterPlaymode();
        }

        [InitializeOnLoadMethod]
        static void Resume()
        {
            if (!SessionState.GetBool("Mumei.TitleHoverCapture", false)) return;
            EditorApplication.update += Check;
        }

        static void Check()
        {
            if (!EditorApplication.isPlaying || Time.frameCount < 12) return;
            EditorApplication.update -= Check;
            SessionState.EraseBool("Mumei.TitleHoverCapture");
            try
            {
                var g = GameBootstrap.Instance;
                if (g == null) throw new System.Exception("No GameBootstrap");
                g.StartCoroutine(Sequence());
            }
            catch (System.Exception e)
            {
                Debug.LogException(e);
                EditorApplication.Exit(1);
            }
        }

        static IEnumerator Sequence()
        {
            yield return null;
            yield return new WaitForSecondsRealtime(0.8f);
            Shot(Path.Combine(OutDir, "title_rest.png"));

            var target = Object.FindObjectsOfType<Button>().FirstOrDefault(b => b.name == "TitleBtn_1");
            if (target == null) throw new System.Exception("TitleBtn_1 missing");
            var data = new PointerEventData(EventSystem.current);
            ExecuteEvents.Execute(target.gameObject, data, ExecuteEvents.pointerEnterHandler);
            yield return new WaitForSecondsRealtime(0.55f);
            Shot(Path.Combine(OutDir, "title_hover.png"));

            ExecuteEvents.Execute(target.gameObject, data, ExecuteEvents.pointerExitHandler);
            yield return new WaitForSecondsRealtime(0.55f);
            Shot(Path.Combine(OutDir, "title_after_exit.png"));
            Debug.Log("TITLE_CAPTURE_DONE");
            EditorApplication.Exit(0);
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
                camera.Render();
                RenderTexture.active = target;
                pixels.ReadPixels(new Rect(0, 0, 1920, 1080), 0, 0);
                pixels.Apply();
                var bytes = pixels.EncodeToPNG();
                File.WriteAllBytes(path, bytes);
                Debug.Log("TITLE_SHOT " + path + " bytes=" + bytes.Length);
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
    }
}
