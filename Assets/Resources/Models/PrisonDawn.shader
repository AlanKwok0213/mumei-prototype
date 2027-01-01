Shader "Mumei/PrisonDawn"
{
    Properties { _MainTex ("Painting", 2D) = "white" {} }
    SubShader
    {
        Pass
        {
            Cull Off
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "UnityCG.cginc"
            sampler2D _MainTex;
            struct Output { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; float3 room : TEXCOORD1; };
            Output vert(appdata_base v)
            {
                Output o;
                o.pos = UnityObjectToClipPos(v.vertex);
                o.room = v.vertex.xyz;
                o.uv = float2(v.vertex.x/640+.5,(v.vertex.y+.25*v.vertex.z+100)/360);
                return o;
            }
            fixed4 frag(Output i) : SV_Target
            {
                float3 paint = tex2D(_MainTex,i.uv).rgb;
                float depth = 904-i.room.z;
                float x = i.room.x+77+depth*.29;
                float window = 1-smoothstep(65,116,abs(x));
                float bars = smoothstep(.03,.19,abs(frac(x/26+.5)-.5));
                float light = window * bars * smoothstep(0,90,depth) * (1-smoothstep(240,460,depth));
                float side = saturate(abs(normalize(cross(ddx(i.room),ddy(i.room))).x));
                return float4(paint*(1-.13*side)+float3(.085,.047,.013)*light,1);
            }
            ENDCG
        }
    }
}
