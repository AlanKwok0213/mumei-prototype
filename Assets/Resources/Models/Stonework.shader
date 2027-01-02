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
            float _Vault, _Dusk, _Molten, _FerryLight;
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
                // Small diamond quads carry an ember phase in red, distinct from flame tips.
                if (abs(v.color.a-.04)<.005)
                {
                    float phase=frac(v.color.r+_Time.y*(.43+.18*v.color.r));
                    v.vertex.y+=phase*.74;
                    v.vertex.x+=phase*(.16+.09*sin(24*v.color.r+_Time.y*3));
                    v.color.rgb=lerp(float3(1,.93,.49),float3(1,.34,.07),phase);
                }
                if (v.color.a < .01)
                {
                    float tip = saturate((v.vertex.y-.08)*3.2)*v.texcoord.y;
                    v.vertex.x += tip*.036*sin(11*_Time.y+v.vertex.z*32);
                    v.vertex.y += tip*.052*sin(8*_Time.y+v.vertex.x*26);
                }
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
                    float3 sky=lerp(lerp(float3(.69,.84,.95),float3(.68,.81,.77),_FerryLight),float3(.33,.38,.59),_Dusk);
                    color=paint*(fill*lerp(1.19,.79,_Dusk)+lerp(float3(.85,.72,.49),float3(.32,.34,.57),_Dusk)*sun);
                    float3 delta=_Brazier-i.local;
                    float warmth=exp(-2.8*length(delta))*(.92+.08*sin(_Time.y*12.7));
                    color+=float3(1,.48,.13)*warmth*(.44+1.6*saturate(dot(n,normalize(delta))));
                    float mist=smoothstep(.55,6.5,i.local.z);
                    float shaft=smoothstep(.48,.88,noise(float2((i.local.x-.45*i.local.y)*2.1,_Time.y*.035)));
                    float low=1-smoothstep(.1,2.2,i.local.y);
                    color=lerp(color,sky,mist*(.57+.26*low));
                    color+=mist*(.055+.15*shaft)*lerp(float3(1,.94,.72),float3(.68,.74,1),_Dusk);
                    color+=float3(1,.47,.13)*.25*exp(-1.65*length(delta));
                    if(abs(i.color.a-.08)<.005)
                    {
                        float2 water=i.local.xz*float2(3,21);
                        float swell=noise(water+float2(_Time.y*.46,_Time.y*.93));
                        float ripple=noise(water*2.2-float2(_Time.y*.76,0));
                        float glint=smoothstep(.69,.78,.62*swell+.38*ripple);
                        color=lerp(i.color.rgb,sky,.12+.37*swell+.23*mist);
                        float3 reflection=lerp(float3(.78,.93,1),float3(.22,.37,.31),_FerryLight);
                        color+=reflection*glint*(1-.61*_Dusk);
                        float bankDepth=i.local.z+.24*sin(i.local.x*1.7)+.12*sin(i.local.x*4.1);
                        float bankMist=_FerryLight*smoothstep(3.8,7,bankDepth);
                        color=lerp(color,sky,.82*bankMist);
                    }
                    if(abs(i.color.a-.12)<.005)
                        color=i.color.rgb*(.64+.17*noise(uv*36))+.08;
                    if(abs(i.color.a-.16)<.005)
                    {
                        float2 flow=float2(i.local.x*6,(i.local.y+i.local.z)*3+_Time.y*.74);
                        float heat=noise(flow)+.25*noise(flow*3.7);
                        color=lerp(float3(.22,.045,.075),float3(1,.25,.02),smoothstep(.33,.66,heat));
                        color+=float3(.25,.56,.18)*smoothstep(.69,.86,heat);
                    }
                    else if(_Molten>.5)
                        color+=float3(.58,.12,.028)*exp(-2.1*abs(i.local.y))*
                            smoothstep(-.2,.75,i.local.z)*(.84+.16*sin(_Time.y*3+i.local.x*6));
                    if(i.color.a<.01) color=lerp(float3(1,.94,.52),float3(1,.31,.055),
                        saturate((i.local.y-.1)*3+.2*noise(uv*16+_Time.y*4)));
                    if(abs(i.color.a-.04)<.005) color=i.color.rgb;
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
