Shader "UI/TitleSunShimmer"
{
    Properties
    {
        _Logo ("Lettering pass", Float) = 0
        [PerRendererData] _MainTex ("Sprite Texture", 2D) = "white" {}
        _Color ("Tint", Color) = (1,1,1,1)
        _AnimTime ("Anim Time", Float) = 0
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
        // Additive warm shimmer over the painted sun.
        Blend One One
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
            float _Logo;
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
                float2 uv = i.texcoord;
                float clipAlpha = UnityGet2DClipping(i.worldPosition.xy, _ClipRect);
                if (_Logo > .5)
                {
                    float3 ink = tex2D(_MainTex, (float2(700,500) + uv * float2(560,200)) / float2(1280,720)).rgb;
                    float mask = 1 - smoothstep(.39,.67,dot(ink,float3(.3,.6,.1)));
                    float sweep = frac((_AnimTime + .18) / 6.8) * 3.9 - .26;
                    float band = abs(uv.x + .085 * uv.y - sweep);
                    float shine = .32 * exp(-band * 20) + .38 * exp(-band * 125);
                    float2 p = (uv - float2(.125,.75)) * float2(560,200);
                    float2 q = (uv - float2(.702,.863)) * float2(560,200);
                    float star = exp(-abs(p.x*p.y)*.12-length(p)*.11) * pow(saturate(cos(_AnimTime*1.8-1)),12);
                    star += exp(-abs(q.x*q.y)*.12-length(q)*.11) * pow(saturate(cos(_AnimTime*1.8-3)),12);
                    return float4(float3(1,.79,.39)*(mask*shine+star)*clipAlpha*i.color.a,0);
                }
                fixed4 tex = tex2D(_MainTex, uv);
                // Slow dignified pulse — warm, restrained, not glitter.
                float breathe = 0.50 + 0.50 * sin(_AnimTime * 6.2831853 / 4.8);
                float soft = 0.18 * sin(_AnimTime * 6.2831853 / 7.2 + i.texcoord.x * 2.4);
                float strength = .31 + saturate(breathe + soft) * .49;
                fixed3 rgb = tex.rgb * i.color.rgb * tex.a * i.color.a * strength;
                float2 p = uv - .5;
                float radius = length(p);
                float angle = atan2(p.y, p.x + .00001) - _AnimTime * .082;
                float rays = pow(.5+.5*cos(13*angle + sin(5*angle)), 6);
                rays += .48 * pow(.5+.5*cos(29*angle+_AnimTime*.71), 10);
                float falloff = smoothstep(.064,.11,radius)*(1-smoothstep(.12,.49,radius));
                rgb += float3(1,.65,.22)*rays*falloff*(.16+.07*sin(angle*7+_AnimTime*2.3))*i.color.a;
                float a = UnityGet2DClipping(i.worldPosition.xy, _ClipRect);
                return fixed4(rgb * a, 0);
            }
            ENDCG
        }
    }
}
