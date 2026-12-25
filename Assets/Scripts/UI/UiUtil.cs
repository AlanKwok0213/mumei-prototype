using UnityEngine;
using UnityEngine.UI;

namespace Mumei
{
    public static class UiUtil
    {
        static Font font;
        public static Font DefaultFont()
        {
            if (font == null)
                font = Font.CreateDynamicFontFromOSFont(new[] { "Microsoft JhengHei", "Microsoft YaHei", "PingFang TC", "Noto Sans CJK TC", "Arial" }, 24);
            return font != null ? font : Resources.GetBuiltinResource<Font>("LegacyRuntime.ttf");
        }
    }
}
