using UnityEngine;
using UnityEngine.UI;

namespace Mumei
{
    /// <summary>
    /// Title-screen button motion: smooth enlarge and a gold flourish while the pointer is over it.
    /// Idle breathing stays at or above rest scale so the painted button underneath stays covered.
    /// </summary>
    public class TitleButtonMotion : MenuFocusMotion
    {
        public float hoverScale = 1.08f;
        public float idleAmplitude = 0f;
        public float speed = 9f;

        CanvasGroup _glow;
        RectTransform _flourish;
        readonly Image[] _gems = new Image[2];
        float _width;
        float _clock;
        float _t;
        float _phase;
        // Set by the video capture so batch-mode frames advance at a fixed 1/30 s.
        public static float CaptureDelta = -1f;

        public bool Hovering => Focused;

        public void Bind(CanvasGroup glow, RectTransform flourish, float phase)
        {
            _glow = glow;
            _flourish = flourish;
            _phase = phase;
            _width = ((RectTransform)transform).sizeDelta.x;
            for (int i = 0; i < _gems.Length; i++)
            {
                var gem = new GameObject("GoldSeal", typeof(RectTransform), typeof(Image)).GetComponent<Image>();
                gem.transform.SetParent(transform, false);
                gem.raycastTarget = false;
                gem.rectTransform.sizeDelta = new Vector2(10, 10);
                gem.rectTransform.localRotation = Quaternion.Euler(0, 0, 45);
                var edge = gem.gameObject.AddComponent<Outline>();
                edge.effectColor = new Color(.22f, .11f, .035f, .95f);
                _gems[i] = gem;
            }
            Apply(0f, 1f);
        }

        protected override void OnDisable()
        {
            base.OnDisable();
            _t = 0f;
            if (_glow) Apply(0, 1);
        }

        void Update()
        {
            float goal = Focused ? 1f : 0f;
            float dt = CaptureDelta > 0f ? CaptureDelta : Time.unscaledDeltaTime;
            _clock += dt;
            _t = Mathf.MoveTowards(_t, goal, dt * speed);
            float eased = _t * _t * (3f - 2f * _t);
            float idle = (1f - eased) * (0.5f + 0.5f * Mathf.Sin(Time.unscaledTime * 2.1f + _phase)) * idleAmplitude;
            float scale = Mathf.Lerp(1f + idle, hoverScale, eased);
            // Small extra pop as the hover settles, then hold the enlarged size.
            float pop = Mathf.Sin(eased * Mathf.PI) * 0.018f;
            Apply(eased, Pressed ? 1.01f : scale + pop);
        }

        void Apply(float eased, float scale)
        {
            transform.localScale = new Vector3(scale, scale, 1f);
            float pulse = .5f + .5f * Mathf.Sin(_clock * 4f + _phase);
            if (_glow != null) _glow.alpha = eased * (.78f + .22f * pulse);
            for (int i = 0; i < _gems.Length; i++)
            {
                var gem = _gems[i];
                if (!gem) continue;
                float inset = Mathf.Lerp(14f, 43f + 4f * pulse, eased);
                gem.rectTransform.anchoredPosition = Vector2.right * ((i * 2 - 1) * (_width / 2 - inset));
                gem.color = new Color(1f, .69f + .18f * pulse, .24f, eased);
            }
            if (_flourish != null)
            {
                float fs = Mathf.Lerp(0.72f, 1f, eased);
                _flourish.localScale = new Vector3(fs, fs, 1f);
            }
        }
    }
}
