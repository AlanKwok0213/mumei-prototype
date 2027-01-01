Shader "Mumei/InkFantasy"
{
    Properties
    {
        _MainTex ("Paint", 2D) = "white" {}
        _SkinTint ("Skin multiplier", Vector) = (1,1,1,1)
        _Ink ("Ink", Color) = (0.13,0.075,0.092,1)
        _Stroke ("Outline pixels", Range(0,5)) = 2.1
    }
    SubShader
    {
        Tags { "RenderType"="Opaque" }
        Pass
        {
            Cull Front
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "UnityCG.cginc"
            fixed4 _Ink;
            float _Stroke;
            float4 vert(appdata_base v) : SV_POSITION
            {
                float4 p = UnityObjectToClipPos(v.vertex);
                float2 n = mul((float3x3)UNITY_MATRIX_V, UnityObjectToWorldNormal(v.normal)).xy;
                p.xy += n * rsqrt(max(dot(n,n),0.04)) * (2 * _Stroke * p.w / _ScreenParams.xy);
                return p;
            }
            fixed4 frag() : SV_Target { return _Ink; }
            ENDCG
        }
        Pass
        {
            Tags { "LightMode"="ForwardBase" }
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "UnityCG.cginc"
            sampler2D _MainTex;
            float4 _SkinTint;
            float4 _MainTex_ST;
            struct Varyings
            {
                float4 pos : SV_POSITION;
                float2 uv : TEXCOORD0;
                float3 normal : TEXCOORD1;
            };
            Varyings vert(appdata_base v)
            {
                Varyings o;
                o.pos = UnityObjectToClipPos(v.vertex);
                o.uv = TRANSFORM_TEX(v.texcoord, _MainTex);
                o.normal = mul((float3x3)UNITY_MATRIX_V, UnityObjectToWorldNormal(v.normal));
                return o;
            }
            fixed4 frag(Varyings i) : SV_Target
            {
                float3 n = normalize(i.normal);
                float3 paint = tex2D(_MainTex,i.uv).rgb;
                #ifndef UNITY_COLORSPACE_GAMMA
                paint = LinearToGammaSpace(paint);
                #endif
                float skin = smoothstep(.04, .15, paint.r - paint.b) * smoothstep(.18, .38, paint.r);
                paint *= lerp(float3(1,1,1), _SkinTint.rgb, skin);
                float value = dot(paint,float3(.299,.587,.114));
                paint = saturate(lerp(value.xxx,paint,1.24));
                float key = dot(n,normalize(float3(-.47,.69,.56)));
                float3 tone = lerp(float3(.58,.55,.73),float3(.88,.83,.89),smoothstep(-.22,-.10,key));
                tone = lerp(tone,float3(1.14,1.07,.98),smoothstep(.22,.31,key));
                float edge = smoothstep(.55,.93,1-saturate(n.z)) * saturate(n.y+.45*n.x+.3);
                float3 color = paint * tone + float3(.065,.033,.03) * smoothstep(.73,.85,key)
                    + float3(.36,.24,.13) * edge + float3(.024,.013,.027);
                #ifndef UNITY_COLORSPACE_GAMMA
                color = GammaToLinearSpace(saturate(color));
                #endif
                return fixed4(color,1);
            }
            ENDCG
        }
    }
    FallBack "Diffuse"
}
