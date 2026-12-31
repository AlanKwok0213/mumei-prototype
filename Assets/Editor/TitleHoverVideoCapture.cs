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
    public static class TitleHoverVideoCapture
    {
        const int Fps = 30;
        static string OutDir => System.Environment.GetEnvironmentVariable("TITLE_VIDEO_OUT")
            ?? "/workspace/title-hover/video/frames";
        static int frameIndex;

        public static void Run()
        {
            if (!Application.isBatchMode) throw new System.InvalidOperationException("Batch mode only");
            Directory.CreateDirectory(OutDir);
            foreach (var f in Directory.GetFiles(OutDir, "frame_*.png")) File.Delete(f);
            AssetDatabase.Refresh(ImportAssetOptions.ForceUpdate);
            EditorSceneManager.OpenScene("Assets/Scenes/Bootstrap.unity");
            SessionState.SetBool("Mumei.TitleHoverVideoCapture", true);
            EditorApplication.EnterPlaymode();
        }

        [InitializeOnLoadMethod]
        static void Resume()
        {
            if (!SessionState.GetBool("Mumei.TitleHoverVideoCapture", false)) return;
            EditorApplication.update += Check;
        }

        static void Check()
        {
            if (!EditorApplication.isPlaying || Time.frameCount < 12) return;
            EditorApplication.update -= Check;
            SessionState.EraseBool("Mumei.TitleHoverVideoCapture");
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

        static Button FindBtn(int index)
        {
            var b = Object.FindObjectsOfType<Button>().FirstOrDefault(x => x.name == "TitleBtn_" + index);
            if (b == null) throw new System.Exception("TitleBtn_" + index + " missing");
            return b;
        }

        static IEnumerator Sequence()
        {
            Time.captureFramerate = Fps;
            TitleButtonMotion.CaptureDelta = 1f / Fps;
            frameIndex = 0;
            yield return null;
            yield return null;

            // Short rest.
            for (int i = 0; i < 36; i++) { Shot(); yield return null; }

            var data = new PointerEventData(EventSystem.current);
            for (int b = 0; b < 4; b++)
            {
                var target = FindBtn(b);
                ExecuteEvents.Execute(target.gameObject, data, ExecuteEvents.pointerEnterHandler);
                Debug.Log("TITLE_VIDEO_ENTER " + b + " frame=" + frameIndex);
                for (int i = 0; i < 54; i++) { Shot(); yield return null; }

                ExecuteEvents.Execute(target.gameObject, data, ExecuteEvents.pointerExitHandler);
                Debug.Log("TITLE_VIDEO_EXIT " + b + " frame=" + frameIndex);
                for (int i = 0; i < 27; i++) { Shot(); yield return null; }
            }

            for (int i = 0; i < 30; i++) { Shot(); yield return null; }

            Debug.Log("TITLE_VIDEO_DONE frames=" + frameIndex);
            EditorApplication.Exit(0);
        }

        static void Shot()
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
                var path = Path.Combine(OutDir, "frame_" + frameIndex.ToString("D4") + ".png");
                File.WriteAllBytes(path, pixels.EncodeToPNG());
                frameIndex++;
                if (frameIndex < 8 || (frameIndex % 30)==0) Debug.Log("TITLE_DT frame=" + frameIndex + " dt=" + Time.deltaTime + " udt=" + Time.unscaledDeltaTime + " cap=" + Time.captureFramerate);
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
