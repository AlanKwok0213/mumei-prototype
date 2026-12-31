Shader "UI/TitleCapeFlutter"
{
    Properties
    {
        [PerRendererData] _MainTex ("Sprite Texture", 2D) = "white" {}
        _Color ("Tint", Color) = (1,1,1,1)
        _AnimTime ("Anim Time", Float) = 0
        _Amp ("Amplitude", Float) = 14
        _StencilComp ("Stencil Comparison", Float) = 8
        _Stencil ("Stencil ID", Float) = 0
        _StencilOp ("Stencil Operation", Float) = 0
        _StencilWriteMask ("Stencil Write Mask", Float) = 255
        _StencilReadMask ("Stencil Read Mask", Float) = 255
        _ColorMask ("Color Mask", Float) = 15
    }
    SubShader
    {
        Tags { "Queue"="Transparent" "IgnoreProjector"="True" "RenderType"="Transparent" "PreviewType"="Plane" "CanUseSpriteAtlas"="True" }
        Stencil
        {
            Ref [_Stencil]
            Comp [_StencilComp]
            Pass [_StencilOp]
            ReadMask [_StencilReadMask]
            WriteMask [_StencilWriteMask]
        }
        Cull Off
        Lighting Off
        ZWrite Off
        ZTest [unity_GUIZTestMode]
        Blend SrcAlpha OneMinusSrcAlpha
        ColorMask [_ColorMask]
        Pass
        {
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "UnityCG.cginc"
            #include "UnityUI.cginc"
            struct appdata_t
            {
                float4 vertex : POSITION;
                float4 color : COLOR;
                float2 texcoord : TEXCOORD0;
            };
            struct v2f
            {
                float4 vertex : SV_POSITION;
                fixed4 color : COLOR;
                float2 texcoord : TEXCOORD0;
                float4 worldPosition : TEXCOORD1;
            };
            sampler2D _MainTex;
            fixed4 _Color;
            float _AnimTime;
            float _Amp;
            float4 _ClipRect;
            v2f vert(appdata_t v)
            {
                v2f o;
                o.worldPosition = v.vertex;
                o.vertex = UnityObjectToClipPos(v.vertex);
                o.texcoord = v.texcoord;
                o.color = v.color * _Color;
                return o;
            }
            fixed4 frag(v2f i) : SV_Target
            {
                // Cape crop is source pixels [0,265]..[460,783]. uv.y = 0 is the bottom.
                float sx = i.texcoord.x * 460.0;
                float sy = 783.0 - i.texcoord.y * 518.0;
                float weight = 1.0 - smoothstep(15.0, 426.0, sx);
                float phase = _AnimTime * 1.82 + sx * .014 + sy * .004;
                float gust = 1.08 + .22 * sin(_AnimTime * .91);
                float dy = _Amp * weight * gust * (sin(phase) + .32 * sin(phase * 1.91 + sy * .011));
                float dx = _Amp * .55 * weight * cos(phase * .87 + sy * .009);
                float2 uv;
                uv.x = i.texcoord.x - dx / 460.0;
                uv.y = i.texcoord.y + dy / 518.0;
                fixed4 col = tex2D(_MainTex, uv) * i.color;
                col.a *= UnityGet2DClipping(i.worldPosition.xy, _ClipRect);
                return col;
            }
            ENDCG
        }
    }
}
