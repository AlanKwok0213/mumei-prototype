using UnityEngine;
using UnityEngine.UI;

namespace Mumei
{
    /// <summary>
    /// Looping title background: cape flutter, knight in front of cape, right-side wind
    /// (tree sway), sun shimmer, and birds. Time restarts at 0 whenever
    /// the title is shown again, because ShowTitle rebuilds this object.
    /// </summary>
    public class TitleBackgroundMotion : MonoBehaviour
    {
        public static float CaptureDelta = -1f;
        public float time;

        Material _capeMat;
        Material _treeMat;
        Material _sunMat;
        Material _knightMat;
        RectTransform _sunRt;
        Vector2 _sunHome;
        Vector2 _sunSize;
        Material _logoMat;
        Image[] _birds;
        Vector2[] _home;

        public void BindLettering(Material lettering)
        {
            _logoMat = lettering;
        }

        public void Bind(
            Material capeMat,
            Material treeMat,
            Material sunMat,
            Material knightMat,
            RectTransform sunRt,
            Vector2 sunHome,
            Vector2 sunSize,
            Image[] birds,
            Vector2[] home,
            Material logoMat)
        {
            _capeMat = capeMat;
            _treeMat = treeMat;
            _sunMat = sunMat;
            _knightMat = knightMat;
            _sunRt = sunRt;
            _sunHome = sunHome;
            _sunSize = sunSize;
            _birds = birds;
            _home = home;
            _logoMat = logoMat;
            Apply();
        }

        void OnDestroy()
        {
            Destroy(_capeMat);
            Destroy(_treeMat);
            Destroy(_sunMat);
            Destroy(_knightMat);
            Destroy(_logoMat);
        }

        void Update()
        {
            float dt = CaptureDelta > 0f ? CaptureDelta : Time.unscaledDeltaTime;
            time += dt;
            if (_birds == null)
            {
                _logoMat.SetFloat("_AnimTime", time);
                return;
            }
            Apply();
        }

        void Apply()
        {
            if (_capeMat != null) _capeMat.SetFloat("_AnimTime", time);
            if (_treeMat != null) _treeMat.SetFloat("_AnimTime", time);
            if (_sunMat != null) _sunMat.SetFloat("_AnimTime", time);
            if (_logoMat != null) _logoMat.SetFloat("_AnimTime", time);
            if (_knightMat != null)
            {
                // A shorter inhale and longer release, with a small weight shift above the boots.
                float cycle = time * Mathf.PI * 2f / 3.9f;
                float breath = .0075f * (1f - Mathf.Cos(cycle + .32f * (1f - Mathf.Cos(cycle))));
                _knightMat.SetFloat("_Sway", .005f * Mathf.Sin(cycle * .5f));
                _knightMat.SetFloat("_Breath", breath);
            }
            if (_sunRt != null)
            {
                // Slow proud breathe — scale only, no cheap glitter.
                float pulse = 1f + 0.06f * Mathf.Sin(time * Mathf.PI * 2f / 4.8f);
                _sunRt.sizeDelta = _sunSize * pulse;
                _sunRt.anchoredPosition = _sunHome;
            }
            if (_birds != null)
            {
                for (int i = 0; i < _birds.Length; i++)
                {
                    if (_birds[i] == null) continue;
                    float pass = Mathf.Clamp01(Mathf.Repeat(time - i * .72f, 10f) / (6.2f + i * .25f));
                    float depth = pass / (3.5f - 2.5f * pass);
                    float lift = Mathf.Sin(pass * Mathf.PI) * (12f + i * 3f);
                    var bird = _birds[i];
                    bird.rectTransform.anchoredPosition = _home[i] + new Vector2(625f * depth, lift + depth * (i - 1) * 24);
                    float size = .18f + depth * 2.55f;
                    float flap = .74f + .26f * Mathf.Sin(time * 10f + i * 2f);
                    bird.rectTransform.localScale = new Vector3(size, size * flap, 1f);
                    bird.canvasRenderer.SetAlpha(Mathf.SmoothStep(0, 1, pass * 5) *
                        Mathf.SmoothStep(0, 1, (1 - pass) * 8) * (.55f + .45f * depth));
                }
            }
        }
    }
}
