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
    public static class TitleBgVideoCapture
    {
        const int Fps = 30;
        static string OutDir => System.Environment.GetEnvironmentVariable("TITLE_VIDEO_OUT")
            ?? "/tmp/title-bg/video/frames";
        static int frameIndex;

        public static void Run()
        {
            if (!Application.isBatchMode) throw new System.InvalidOperationException("Batch mode only");
            Directory.CreateDirectory(OutDir);
            foreach (var f in Directory.GetFiles(OutDir, "frame_*.png")) File.Delete(f);
            AssetDatabase.Refresh(ImportAssetOptions.ForceUpdate);
            EditorSceneManager.OpenScene("Assets/Scenes/Bootstrap.unity");
            SessionState.SetBool("Mumei.TitleBgVideoCapture", true);
            EditorApplication.EnterPlaymode();
        }

        [InitializeOnLoadMethod]
        static void Resume()
        {
            if (!SessionState.GetBool("Mumei.TitleBgVideoCapture", false)) return;
            EditorApplication.update += Check;
        }

        static void Check()
        {
            if (!EditorApplication.isPlaying || Time.frameCount < 12) return;
            EditorApplication.update -= Check;
            SessionState.EraseBool("Mumei.TitleBgVideoCapture");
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
            TitleBackgroundMotion.CaptureDelta = 1f / Fps;
            var motion = Object.FindObjectOfType<TitleBackgroundMotion>();
            if (motion != null) motion.time = 0f;
            frameIndex = 0;
            yield return null;
            yield return null;

            // Background animation at rest, long enough to see cape flutter and birds travel.
            for (int i = 0; i < 210; i++) { Shot(); yield return null; }

            var data = new PointerEventData(EventSystem.current);
            var start = FindBtn(0);
            ExecuteEvents.Execute(start.gameObject, data, ExecuteEvents.pointerEnterHandler);
            Debug.Log("TITLE_VIDEO_ENTER 0 frame=" + frameIndex);
            for (int i = 0; i < 50; i++) { Shot(); yield return null; }
            ExecuteEvents.Execute(start.gameObject, data, ExecuteEvents.pointerExitHandler);
            for (int i = 0; i < 16; i++) { Shot(); yield return null; }

            var cont = FindBtn(1);
            ExecuteEvents.Execute(cont.gameObject, data, ExecuteEvents.pointerEnterHandler);
            Debug.Log("TITLE_VIDEO_ENTER 1 frame=" + frameIndex);
            for (int i = 0; i < 46; i++) { Shot(); yield return null; }
            ExecuteEvents.Execute(cont.gameObject, data, ExecuteEvents.pointerExitHandler);
            for (int i = 0; i < 16; i++) { Shot(); yield return null; }

            // Leave the title and come back, so the background animation restarts.
            ExecuteEvents.Execute(start.gameObject, data, ExecuteEvents.pointerClickHandler);
            Debug.Log("TITLE_VIDEO_LEAVE frame=" + frameIndex);
            for (int i = 0; i < 36; i++) { Shot(); yield return null; }
            var back = Object.FindObjectsOfType<Button>().FirstOrDefault(x => x.name == "Btn_返回" || x.name == "返回" || (x.GetComponentInChildren<Text>() != null && x.GetComponentInChildren<Text>().text == "返回"));
            if (back == null) Debug.LogWarning("TITLE_VIDEO_NO_BACK");
            else ExecuteEvents.Execute(back.gameObject, data, ExecuteEvents.pointerClickHandler);
            Debug.Log("TITLE_VIDEO_RETURN frame=" + frameIndex);
            for (int i = 0; i < 120; i++) { Shot(); yield return null; }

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
