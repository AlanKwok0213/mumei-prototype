using UnityEngine;
using UnityEngine.EventSystems;

namespace Mumei
{
    /// <summary>
    /// Title-screen button motion: smooth enlarge and a gold flourish while the pointer is over it.
    /// Idle breathing stays at or above rest scale so the painted button underneath stays covered.
    /// </summary>
    public class TitleButtonMotion : MonoBehaviour, IPointerEnterHandler, IPointerExitHandler
    {
        public float hoverScale = 1.08f;
        public float idleAmplitude = 0f;
        public float speed = 9f;

        CanvasGroup _glow;
        RectTransform _flourish;
        bool _hover;
        float _t;
        float _phase;
        // Set by the video capture so batch-mode frames advance at a fixed 1/30 s.
        public static float CaptureDelta = -1f;

        public bool Hovering => _hover;

        public void Bind(CanvasGroup glow, RectTransform flourish, float phase)
        {
            _glow = glow;
            _flourish = flourish;
            _phase = phase;
            Apply(0f, 1f);
        }

        public void SetHover(bool hover)
        {
            _hover = hover;
        }

        public void OnPointerEnter(PointerEventData eventData) => _hover = true;
        public void OnPointerExit(PointerEventData eventData) => _hover = false;

        void OnDisable()
        {
            _hover = false;
            _t = 0f;
        }

        void Update()
        {
            float goal = _hover ? 1f : 0f;
            float dt = CaptureDelta > 0f ? CaptureDelta : Time.unscaledDeltaTime;
            _t = Mathf.MoveTowards(_t, goal, dt * speed);
            float eased = _t * _t * (3f - 2f * _t);
            float idle = (1f - eased) * (0.5f + 0.5f * Mathf.Sin(Time.unscaledTime * 2.1f + _phase)) * idleAmplitude;
            float scale = Mathf.Lerp(1f + idle, hoverScale, eased);
            // Small extra pop as the hover settles, then hold the enlarged size.
            float pop = Mathf.Sin(eased * Mathf.PI) * 0.018f;
            Apply(eased, scale + pop);
        }

        void Apply(float eased, float scale)
        {
            transform.localScale = new Vector3(scale, scale, 1f);
            if (_glow != null) _glow.alpha = eased;
            if (_flourish != null)
            {
                float fs = Mathf.Lerp(0.72f, 1f, eased);
                _flourish.localScale = new Vector3(fs, fs, 1f);
            }
        }
    }
}
