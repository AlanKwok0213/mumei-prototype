using UnityEngine;
using UnityEngine.UI;

namespace Mumei
{
    /// <summary>
    /// Looping title background: cape flutter, knight in front of cape, right-side wind
    /// (tree sway + drifting leaves), sun shimmer, and birds. Time restarts at 0 whenever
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
        RectTransform[] _birds;
        Vector2[] _home;
        float[] _span;
        float[] _period;
        float[] _phase;
        float[] _bob;
        bool[] _faceRight;
        RectTransform[] _leaves;
        Vector2[] _leafHome;
        float[] _leafSpanX;
        float[] _leafSpanY;
        float[] _leafPeriod;
        float[] _leafPhase;
        float[] _leafSpin;
        float[] _leafSize;

        public void Bind(
            Material capeMat,
            Material treeMat,
            Material sunMat,
            Material knightMat,
            RectTransform sunRt,
            Vector2 sunHome,
            Vector2 sunSize,
            RectTransform[] birds,
            Vector2[] home,
            float[] span,
            float[] period,
            float[] phase,
            float[] bob,
            bool[] faceRight,
            RectTransform[] leaves,
            Vector2[] leafHome,
            float[] leafSpanX,
            float[] leafSpanY,
            float[] leafPeriod,
            float[] leafPhase,
            float[] leafSpin,
            float[] leafSize)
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
            _span = span;
            _period = period;
            _phase = phase;
            _bob = bob;
            _faceRight = faceRight;
            _leaves = leaves;
            _leafHome = leafHome;
            _leafSpanX = leafSpanX;
            _leafSpanY = leafSpanY;
            _leafPeriod = leafPeriod;
            _leafPhase = leafPhase;
            _leafSpin = leafSpin;
            _leafSize = leafSize;
            Apply();
        }

        void Update()
        {
            float dt = CaptureDelta > 0f ? CaptureDelta : Time.unscaledDeltaTime;
            time += dt;
            Apply();
        }

        void Apply()
        {
            if (_capeMat != null) _capeMat.SetFloat("_AnimTime", time);
            if (_treeMat != null) _treeMat.SetFloat("_AnimTime", time);
            if (_sunMat != null) _sunMat.SetFloat("_AnimTime", time);
            if (_knightMat != null)
            {
                // Slow inhale/exhale. Starts at rest, rises, returns. About 5 source pixels at the helmet.
                float breath = 0.0082f * 0.5f * (1f - Mathf.Cos(time * Mathf.PI * 2f / 4.4f));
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
                    float w = time * (Mathf.PI * 2f) / _period[i] + _phase[i];
                    float travel = (1f - Mathf.Cos(w)) * 0.5f;
                    float x = _home[i].x + _span[i] * travel;
                    float y = _home[i].y + Mathf.Sin(w * 2f + _phase[i]) * _bob[i];
                    _birds[i].anchoredPosition = new Vector2(x, y);
                    float flap = 0.82f + 0.18f * Mathf.Sin(time * 14f + _phase[i] * 3f);
                    float velocity = _span[i] * Mathf.Sin(w);
                    float dir = velocity > 0.01f ? -1f : 1f;
                    _birds[i].localScale = new Vector3(dir, flap, 1f);
                }
            }
            if (_leaves != null)
            {
                for (int i = 0; i < _leaves.Length; i++)
                {
                    if (_leaves[i] == null) continue;
                    float w = time * (Mathf.PI * 2f) / _leafPeriod[i] + _leafPhase[i];
                    // Drift across the right side, then wrap via cosine so the loop is seamless.
                    float travel = (1f - Mathf.Cos(w)) * 0.5f;
                    float x = _leafHome[i].x + _leafSpanX[i] * travel;
                    float y = _leafHome[i].y + _leafSpanY[i] * travel
                        + Mathf.Sin(w * 2.1f + _leafPhase[i]) * 10f;
                    _leaves[i].anchoredPosition = new Vector2(x, y);
                    float spin = _leafSpin[i] * time * 57.3f;
                    _leaves[i].localRotation = Quaternion.Euler(0f, 0f, spin);
                    float s = _leafSize[i] * (0.92f + 0.08f * Mathf.Sin(w * 1.7f));
                    _leaves[i].localScale = new Vector3(s, s, 1f);
                }
            }
        }
    }
}
