using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.UI;
using System.IO;
using System.Reflection;
using System.Linq;
using System.Collections;

namespace Mumei.EditorTools
{
    public static class BattleCapture
    {
        const BindingFlags F = BindingFlags.Instance | BindingFlags.NonPublic | BindingFlags.Public;
        static string OutDir => System.Environment.GetEnvironmentVariable("BATTLE_OUT")
            ?? "/workspace/restyle_1108/shots";

        public static void Run()
        {
            if (!Application.isBatchMode) throw new System.InvalidOperationException("Batch mode only");
            Directory.CreateDirectory(OutDir);
            AssetDatabase.Refresh(ImportAssetOptions.ForceUpdate);
            EditorSceneManager.OpenScene("Assets/Scenes/Bootstrap.unity");
            SessionState.SetBool("Mumei.BattleCapture", true);
            EditorApplication.EnterPlaymode();
        }

        [InitializeOnLoadMethod]
        static void Resume()
        {
            if (!SessionState.GetBool("Mumei.BattleCapture", false)) return;
            EditorApplication.update += Check;
        }

        static void Check()
        {
            if (!EditorApplication.isPlaying || Time.frameCount < 12) return;
            EditorApplication.update -= Check;
            SessionState.EraseBool("Mumei.BattleCapture");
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

        static void SeedOwnedGear(PlayerProgress prog)
        {
            if (prog == null) return;
            // Owned-only anime gear for capture QA (matches items_clean / gear_* icons).
            prog.Equip(EquipmentItem.WoodenBlade());
            prog.Equip(EquipmentItem.Armor(true));
            prog.Equip(EquipmentItem.Armor(false));
            prog.Equip(EquipmentItem.RoundShield());
            prog.Equip(EquipmentItem.TravelerBoots());
            prog.AddToPack(EquipmentItem.Bandage());
            prog.AddToPack(EquipmentItem.HealingPotion());
            prog.AddToPack(EquipmentItem.RegenPotion());
            prog.ArrangeInventory();
            Debug.Log("BATTLE_SEED inventory=" + prog.Inventory.Count + " positions=" + prog.Positions.Count);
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
                var cols = pixels.GetPixels32();
                long sum = 0;
                for (int i = 0; i < cols.Length; i += 64) sum += cols[i].r + cols[i].g + cols[i].b;
                int samples = cols.Length / 64;
                float mean = samples > 0 ? (float)sum / (samples * 3f) : 0f;
                Debug.Log("BATTLE_SHOT " + path + " bytes=" + bytes.Length + " sampleMean=" + mean);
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
            var prog = Get(g, "_progress") as PlayerProgress;
            if (prog == null)
            {
                var btn = Object.FindObjectsOfType<Button>().FirstOrDefault(b =>
                    b.name.Contains("卷宗") || b.name.StartsWith("Btn_"));
                if (btn != null) btn.onClick.Invoke();
                yield return null;
                yield return null;
                prog = Get(g, "_progress") as PlayerProgress;
            }
            if (prog == null) throw new System.Exception("No progress");

            SeedOwnedGear(prog);

            Call(g, "StartCombat", false, false, "bg_ruins");
            for (int i = 0; i < 50; i++) yield return null;

            // Normal battle capture: do not open the bag overlay.
            for (int i = 0; i < 25; i++) yield return null;

            string path = Path.Combine(OutDir, "battle_paperdoll_normal.png");
            Shot(path);
            yield return CaptureMotion(g);
            yield return null;

            // Plate-only (hide bag overlay if present)
            try
            {
                foreach (var t in Object.FindObjectsOfType<Transform>())
                {
                    if (t.name.IndexOf("Bag", System.StringComparison.OrdinalIgnoreCase) >= 0 &&
                        t.name.IndexOf("Overlay", System.StringComparison.OrdinalIgnoreCase) >= 0)
                        t.gameObject.SetActive(false);
                }
            }
            catch { }
            yield return null;
            yield return null;
            Shot(Path.Combine(OutDir, "battle_screen_plate.png"));
            yield return null;

            bool ok = File.Exists(path) && new FileInfo(path).Length > 80000;
            Debug.Log("BATTLE_CAPTURE_OK " + path + " exists=" + File.Exists(path) + " bytes=" + (File.Exists(path) ? new FileInfo(path).Length : 0) + " ok=" + ok);
            EditorApplication.Exit(ok ? 0 : 2);
        }

        static System.Collections.IEnumerator CaptureMotion(GameBootstrap g)
        {
            var player = Get(g, "_playerRig") as HumanoidPaperDollRig;
            var enemy = Get(g, "_enemyRig") as HumanoidPaperDollRig;
            if (player == null) yield break;
            player.PlayAnim(RigAnimState.Idle);
            for (int i = 0; i < 8; i++) yield return null;
            Shot(Path.Combine(OutDir, "motion_idle.png"));

            player.PlayAnim(RigAnimState.Move, 0.80f);
            yield return new WaitForSeconds(0.20f);
            Shot(Path.Combine(OutDir, "motion_walk_a.png"));
            yield return new WaitForSeconds(0.40f);
            Shot(Path.Combine(OutDir, "motion_walk_b.png"));

            player.PlayAnim(RigAnimState.Attack, 0.80f);
            yield return new WaitForSeconds(0.40f);
            Shot(Path.Combine(OutDir, "motion_attack.png"));

            if (enemy != null) enemy.PlayAnim(RigAnimState.Hit, 0.80f);
            yield return new WaitForSeconds(0.40f);
            Shot(Path.Combine(OutDir, "motion_hit.png"));

            var prog = Get(g, "_progress") as PlayerProgress;
            if (prog != null)
            {
                prog.MissingLimbs |= 1 << (int)BodyPart.LeftLeg;
                Call(g, "RefreshCombatView");
                player.PlayAnim(RigAnimState.Move, 0.80f);
                yield return new WaitForSeconds(0.20f);
                Shot(Path.Combine(OutDir, "motion_stump_limp.png"));
                prog.MissingLimbs &= ~(1 << (int)BodyPart.LeftLeg);
                Call(g, "RefreshCombatView");
            }

            if (prog != null)
            {
                prog.Armor = null;
                prog.Boots = null;
                prog.Shield = null;
                prog.Weapon = null;
                prog.Helmet = null;
                Call(g, "RefreshCombatView");
                player.PlayAnim(RigAnimState.Idle);
                for (int i = 0; i < 6; i++) yield return null;
                Shot(Path.Combine(OutDir, "motion_unequipped.png"));
            }
        }

    }
}
