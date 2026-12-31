using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.UI;

namespace Mumei
{
    public abstract class MenuFocusMotion : MonoBehaviour, IPointerEnterHandler, IPointerExitHandler,
        IPointerDownHandler, IPointerUpHandler, ISelectHandler, IDeselectHandler
    {
        bool _hover, _pressed, _selected;
        Button _button;
        protected bool Focused => (_hover || _selected) && (!_button || _button.IsInteractable());
        protected bool Pressed => _pressed && _hover && Focused;
        protected virtual void Awake() => _button = GetComponent<Button>();
        public void SetHover(bool hover) => _hover = hover;
        public void OnPointerEnter(PointerEventData e) => _hover = true;
        public void OnPointerExit(PointerEventData e) => _hover = false;
        public void OnPointerDown(PointerEventData e) => _pressed = e.button == PointerEventData.InputButton.Left;
        public void OnPointerUp(PointerEventData e) => _pressed = false;
        public void OnSelect(BaseEventData e) => _selected = !(e is PointerEventData);
        public void OnDeselect(BaseEventData e) => _selected = false;
        protected virtual void OnDisable() => _hover = _pressed = _selected = false;
    }

    public class UiHoverFx : MenuFocusMotion
    {
        public float hoverScale = 1.24f;
        CanvasGroup _glow;
        float _t;
        Vector3 _base = Vector3.one;

        public void Bind(CanvasGroup glow)
        {
            _glow = glow;
            _base = transform.localScale;
        }

        protected override void OnDisable()
        {
            base.OnDisable();
            _t = 0f;
            transform.localScale = _base;
            if (_glow != null) _glow.alpha = 0f;
        }

        void Update()
        {
            float goal = Focused ? 1f : 0f;
            _t = Mathf.MoveTowards(_t, goal, Time.unscaledDeltaTime * 12f);
            float eased = _t * _t * (3f - 2f * _t);
            float pop = Mathf.Sin(eased * Mathf.PI) * 0.025f;
            float scale = Pressed ? .97f : Mathf.Lerp(1f, hoverScale, eased) + pop;
            transform.localScale = _base * scale;
            if (_glow != null)
            {
                _glow.alpha = eased * (.88f + .12f * Mathf.Sin(Time.unscaledTime * 4f));
                float pulse = 1f + 0.025f * Mathf.Sin(Time.unscaledTime * 5f) * eased;
                _glow.transform.localScale = Vector3.one * Mathf.Lerp(0.94f, 1.06f, eased) * pulse;
            }
        }
    }

    public class UiEntranceFx : MonoBehaviour
    {
        CanvasGroup _group;
        Vector3 _base = Vector3.one;
        float _t;
        bool _started;

        void OnEnable()
        {
            if (!_started) Replay();
        }

        public void Replay()
        {
            _group = GetComponent<CanvasGroup>();
            if (_group == null) _group = gameObject.AddComponent<CanvasGroup>();
            if (_base == Vector3.zero) _base = Vector3.one;
            if (!_started) _base = transform.localScale == Vector3.zero ? Vector3.one : transform.localScale;
            _t = 0f;
            _started = true;
            Apply(0f);
        }

        public void Finish()
        {
            _t = 1f;
            _started = true;
            if (_group == null) _group = GetComponent<CanvasGroup>();
            transform.localScale = _base == Vector3.zero ? Vector3.one : _base;
            if (_group != null) _group.alpha = 1f;
        }

        void Update()
        {
            if (!_started || _t >= 1f) return;
            _t = Mathf.Min(1f, _t + Time.unscaledDeltaTime / 0.38f);
            float eased = 1f - Mathf.Pow(1f - _t, 3f);
            Apply(eased);
        }

        void Apply(float eased)
        {
            // Stay bright and readable — never fade from near-black.
            if (_group != null) _group.alpha = Mathf.Lerp(.42f, 1f, eased);
            transform.localScale = _base * Mathf.Lerp(1.035f, 1f, eased);
        }
    }

    public class UiBannerShimmerFx : MonoBehaviour
    {
        Image _image;
        Color _base;
        float _phase;

        public void Bind(Image image, float phase = 0f)
        {
            _image = image;
            _base = image != null ? image.color : Color.white;
            _phase = phase;
        }

        void Update()
        {
            if (_image == null) return;
            float wave = 0.5f + 0.5f * Mathf.Sin(Time.unscaledTime * 2.6f + _phase);
            float dim = 1f - wave;
            _image.color = new Color(
                _base.r,
                _base.g * (1f - 0.06f * dim),
                _base.b * (1f - 0.10f * dim),
                _base.a);
        }
    }

    public class RichPageMarker : MonoBehaviour
    {
        public System.Action Enrich;
        int _frames;

        void Update()
        {
            _frames++;
            if (_frames < 2) return;
            var enrich = Enrich;
            Enrich = null;
            if (enrich != null) enrich();
            enabled = false;
        }
    }
}
