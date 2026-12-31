Shader "UI/TitleKnightBreath"
{
    Properties
    {
        [PerRendererData] _MainTex ("Sprite Texture", 2D) = "white" {}
        _MaskTex ("Body Mask", 2D) = "black" {}
        _Color ("Tint", Color) = (1,1,1,1)
        _Breath ("Breath", Float) = 0
        _Sway ("Sway", Float) = 0
        _FootUV ("Foot UV", Float) = 0.253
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
            sampler2D _MaskTex;
            fixed4 _Color;
            float _Breath;
            float _Sway;
            float _FootUV;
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
                // Vertical stretch anchored at the boots. _Breath >= 0 raises the upper body.
                // Cliff, scenery and free cape strips are outside the body mask and stay still.
                float2 uv = i.texcoord;
                float2 src = uv;
                float rise = max(_Breath, 0.0);
                if (uv.y > _FootUV)
                {
                    // Unity UV y grows upward. Dividing samples lower source pixels, so the body rises.
                    src.y = _FootUV + (uv.y - _FootUV) / (1.0 + rise);
                    src.x -= _Sway * smoothstep(_FootUV, .93, uv.y);
                }
                fixed maskSrc = tex2D(_MaskTex, src).r;
                fixed4 stretched = tex2D(_MainTex, src);
                fixed4 original = tex2D(_MainTex, uv);
                fixed4 col = lerp(original, stretched, saturate(maskSrc * 1.6));
                col *= i.color;
                col.a *= UnityGet2DClipping(i.worldPosition.xy, _ClipRect);
                return col;
            }
            ENDCG
        }
    }
}
