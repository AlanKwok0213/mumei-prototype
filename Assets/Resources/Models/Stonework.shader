Shader "Mumei/Stonework"
{
    SubShader
    {
        Pass
        {
            Cull Off
            CGPROGRAM
            #pragma target 3.0
            #pragma vertex vert
            #pragma fragment frag
            #include "UnityCG.cginc"
            #include "StageLight.cginc"
            float _Vault, _Dusk;
            float3 _Brazier;
            struct Output
            {
                float4 pos : SV_POSITION;
                float3 world : TEXCOORD0;
                float3 normal : TEXCOORD1;
                float3 local : TEXCOORD2;
                float2 edge : TEXCOORD3;
                float4 color : COLOR;
            };
            Output vert(appdata_full v)
            {
                Output o;
                o.pos=UnityObjectToClipPos(v.vertex);
                o.normal=UnityObjectToWorldNormal(v.normal);
                o.local=v.vertex.xyz;
                o.world=mul(unity_ObjectToWorld,v.vertex).xyz;
                o.color=v.color;
                o.edge=v.texcoord.xy;
                return o;
            }
            float hash(float2 p)
            {
                float3 q=frac(float3(p.xyx)*float3(.1031,.103,.0973));
                q+=dot(q,q.yzx+33.33);
                return frac((q.x+q.y)*q.z);
            }
            float noise(float2 p)
            {
                float2 a=floor(p), t=frac(p);
                t=t*t*(3-2*t);
                return lerp(lerp(hash(a),hash(a+float2(1,0)),t.x),
                    lerp(hash(a+float2(0,1)),hash(a+1),t.x),t.y);
            }
            fixed4 frag(Output i) : SV_Target
            {
                float3 n=normalize(i.normal);
                float2 uv=i.local.xy+float2(i.local.z*.73,i.local.z*.93);
                float grain=.69+.34*noise(uv*15)+.22*noise(uv*67)+.12*noise(uv*210);
                float3 paint=i.color.rgb*grain;
                float2 pixels=min(i.edge,1-i.edge)/max(fwidth(i.edge),.00001);
                float bevel=smoothstep(.15,1.4,min(pixels.x,pixels.y));
                paint*=.78+.22*bevel;
                paint+=float3(.095,.08,.054)*(1-bevel)*step(.5,i.edge.y);
                float sun=sunlight(i.world)*saturate(dot(n,_StageDirection));
                float3 fill=float3(.48,.53,.67)*(.78+.18*n.y-.12*n.z);
                float glow=_Vault*exp(-2.7*distance(i.local,float3(.57,.92,1)));
                float3 color=paint*(fill+float3(2.95,2.12,1.08)*sun+float3(1,.67,.32)*glow);
                color+=float3(.31,.18,.066)*glow;
                if (_Vault > .5)
                    color=lerp(color,float3(1,.82,.57),.70*smoothstep(1.5,6,i.local.z));
                else
                {
                    float3 sky=lerp(float3(.69,.84,.95),float3(.27,.28,.43),_Dusk);
                    color=paint*(fill*lerp(1.19,.79,_Dusk)+lerp(float3(.85,.72,.49),float3(.32,.34,.57),_Dusk)*sun);
                    float3 delta=_Brazier-i.local;
                    float warmth=exp(-2.8*length(delta))*(.92+.08*sin(_Time.y*12.7));
                    color+=float3(1,.48,.13)*warmth*(.44+1.6*saturate(dot(n,normalize(delta))));
                    if(i.color.a<.01) color=float3(1,.55+.38*noise(uv*16+_Time.y*4),.12);
                    color=lerp(color,sky,.87*smoothstep(1.1,10,i.local.z));
                }
                #ifndef UNITY_COLORSPACE_GAMMA
                color=GammaToLinearSpace(saturate(color));
                #endif
                return float4(color,1);
            }
            ENDCG
        }
    }
}
