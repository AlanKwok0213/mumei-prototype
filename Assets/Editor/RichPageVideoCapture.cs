using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.UI;
using System.IO;
using System.Reflection;
using System.Collections;

namespace Mumei.EditorTools
{
    public static class RichPageVideoCapture
    {
        const BindingFlags F = BindingFlags.Instance | BindingFlags.NonPublic | BindingFlags.Public;
        static string OutDir => System.Environment.GetEnvironmentVariable("RICH_VIDEO_OUT") ?? "/workspace/page-restyle/video/frames";
        static int frameIndex;

        public static void Run()
        {
            if (!Application.isBatchMode) throw new System.InvalidOperationException("Batch mode only");
            Directory.CreateDirectory(OutDir);
            foreach (var f in Directory.GetFiles(OutDir, "frame_*.png")) File.Delete(f);
            AssetDatabase.Refresh();
            EditorSceneManager.OpenScene("Assets/Scenes/Bootstrap.unity");
            SessionState.SetBool("Mumei.RichPageVideoCapture", true);
            EditorApplication.EnterPlaymode();
        }

        [InitializeOnLoadMethod]
        static void Resume()
        {
            if (!SessionState.GetBool("Mumei.RichPageVideoCapture", false)) return;
            EditorApplication.update += Check;
        }

        static void Check()
        {
            if (!EditorApplication.isPlaying || Time.frameCount < 12) return;
            EditorApplication.update -= Check;
            SessionState.EraseBool("Mumei.RichPageVideoCapture");
            var g = GameBootstrap.Instance;
            if (g == null) { EditorApplication.Exit(1); return; }
            g.StartCoroutine(Sequence(g));
        }

        static void Call(object o, string name, params object[] args)
        {
            foreach (var cand in o.GetType().GetMethods(F))
            {
                if (cand.Name != name || cand.GetParameters().Length != args.Length) continue;
                cand.Invoke(o, args);
                return;
            }
            throw new System.Exception("Missing " + name);
        }

        static void Shot()
        {
            var camera = Camera.main;
            var canvas = Object.FindObjectOfType<Canvas>();
            var prevMode = canvas.renderMode;
            var prevCam = canvas.worldCamera;
            var target = RenderTexture.GetTemporary(1280, 720, 24, RenderTextureFormat.ARGB32);
            var previous = RenderTexture.active;
            var pixels = new Texture2D(1280, 720, TextureFormat.RGB24, false);
            try
            {
                camera.targetTexture = target;
                canvas.renderMode = RenderMode.ScreenSpaceCamera;
                canvas.worldCamera = camera;
                canvas.planeDistance = 1f;
                Canvas.ForceUpdateCanvases();
                camera.Render();
                RenderTexture.active = target;
                pixels.ReadPixels(new Rect(0, 0, 1280, 720), 0, 0);
                pixels.Apply();
                File.WriteAllBytes(Path.Combine(OutDir, $"frame_{frameIndex:0000}.png"), pixels.EncodeToPNG());
                frameIndex++;
            }
            finally
            {
                canvas.renderMode = prevMode;
                canvas.worldCamera = prevCam;
                camera.targetTexture = null;
                RenderTexture.active = previous;
                RenderTexture.ReleaseTemporary(target);
                Object.Destroy(pixels);
            }
        }

        static UiHoverFx FindHover(string label)
        {
            if (label == "返回")
            {
                var back = GameObject.Find("Btn_返回");
                if (back != null) return back.GetComponent<UiHoverFx>();
            }
            foreach (var t in Object.FindObjectsOfType<Text>())
            {
                if (t.text != label) continue;
                var fx = t.GetComponentInParent<UiHoverFx>();
                if (fx != null) return fx;
            }
            return null;
        }

        static IEnumerator Record(float seconds)
        {
            float end = Time.realtimeSinceStartup + seconds;
            while (Time.realtimeSinceStartup < end)
            {
                Shot();
                yield return new WaitForSecondsRealtime(1f / 20f);
            }
        }

        static IEnumerator Sequence(GameBootstrap g)
        {
            yield return null;
            Call(g, "Slots", true);
            yield return Record(1.0f);
            var hover = FindHover("返回");
            if (hover != null) hover.SetHover(true);
            yield return Record(1.2f);
            if (hover != null) hover.SetHover(false);
            yield return Record(0.35f);

            Call(g, "Settings");
            yield return Record(1.0f);
            hover = FindHover("返回");
            if (hover == null) hover = FindHover("返回");
            if (hover != null) hover.SetHover(true);
            yield return Record(1.15f);
            if (hover != null) hover.SetHover(false);
            yield return Record(0.3f);

            g.TestOpenCreation(1);
            yield return Record(1.0f);
            hover = FindHover("返回");
            if (hover != null) hover.SetHover(true);
            yield return Record(1.15f);
            if (hover != null) hover.SetHover(false);
            yield return Record(0.3f);

            Call(g, "DoShop", FindShop(g));
            yield return Record(1.1f);
            hover = FindHover("離開");
            if (hover != null) hover.SetHover(true);
            yield return Record(1.2f);

            Debug.Log("RICH_VIDEO_DONE " + frameIndex);
            EditorApplication.Exit(0);
        }

        static MapNode FindShop(GameBootstrap g)
        {
            var prog = new PlayerProgress();
            prog.HeroNameZh = "無銘之徒";
            prog.Weapon = EquipmentItem.Fist();
            var pf = g.GetType().GetField("_progress", F);
            pf.SetValue(g, prog);
            Call(g, "NextRegion", "");
            var map = g.GetType().GetField("_map", F).GetValue(g) as MapGenerator;
            if (map != null)
                foreach (var n in map.Nodes)
                    if (n != null && n.Type == NodeType.Shop) return n;
            return map.Nodes[0];
        }
    }
}
