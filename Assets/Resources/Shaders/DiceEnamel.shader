Shader "Mumei/DiceEnamel"
{
    Properties
    {
        [PerRendererData] _MainTex ("Rune", 2D) = "white" {}
        _Enamel ("Enamel", Color) = (1,1,1,1)
    }
    SubShader
    {
        Tags { "Queue"="Transparent" "RenderType"="Transparent" "CanUseSpriteAtlas"="True" }
        Cull Off ZWrite Off Blend SrcAlpha OneMinusSrcAlpha
        Pass
        {
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "UnityCG.cginc"
            sampler2D _MainTex;
            fixed4 _Enamel;
            struct Vertex { float4 position : POSITION; float2 uv : TEXCOORD0; fixed4 color : COLOR; };
            struct Output { float4 position : SV_POSITION; float2 uv : TEXCOORD0; fixed4 color : COLOR; };
            Output vert(Vertex v)
            {
                Output o;
                o.position = UnityObjectToClipPos(v.position);
                o.uv = v.uv;
                o.color = v.color;
                return o;
            }
            fixed4 frag(Output i) : SV_Target
            {
                fixed4 rune = tex2D(_MainTex,i.uv);
                // Retain the bright ivory symbols and gold borders over the enamel.
                half ink = smoothstep(.43,.68,min(rune.r,rune.g));
                half shade = .66 + .7 * max(rune.r,max(rune.g,rune.b));
                return fixed4(lerp(_Enamel.rgb * shade,rune.rgb,ink),rune.a) * i.color;
            }
            ENDCG
        }
    }
}
