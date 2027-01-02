Shader "Mumei/InkFantasy"
{
    Properties
    {
        _MainTex ("Paint", 2D) = "white" {}
        _Face ("Face shading", Range(0,1)) = 0
        _GroundShadow ("Preview floor shadow", Float) = 0
        _Finish ("Body / matte / hair / metal", Float) = 0
        _Pigment ("Accessory pigment", Vector) = (1,1,1,1)
        _SkinTint ("Skin multiplier", Vector) = (1,1,1,1)
        _ArmorLight ("Armor light", Vector) = (1,1,1,1)
        _Ink ("Ink", Color) = (0.13,0.075,0.092,1)
        _Stroke ("Outline pixels", Range(0,5)) = 2.1
    }
    SubShader
    {
        Tags { "RenderType"="Opaque" }
        Pass
        {
            Cull Off
            ZWrite Off
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "UnityCG.cginc"
            float _GroundShadow;
            float4 _StageSun;
            float4 vert(appdata_base v) : SV_POSITION
            {
                float3 p = UnityObjectToViewPos(v.vertex);
                float height = max(0,p.y+.5);
                p.xy = float2(p.x-.32*height,-.5+.14*(p.z+3)-.06*height);
                p.z = -4;
                return mul(UNITY_MATRIX_P,float4(p,1));
            }
            fixed4 frag() : SV_Target
            {
                clip(_GroundShadow-.5);
                clip(.5-_StageSun.w);
                return fixed4(.016,.01,.025,.38);
            }
            ENDCG
        }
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
            #pragma target 3.0
            #pragma vertex vert
            #pragma fragment frag
            #include "UnityCG.cginc"
            sampler2D _MainTex;
            #include "StageLight.cginc"
            float4 _SkinTint;
            float4 _ArmorLight;
            float _Face, _Finish;
            float4 _StageSun;
            float4 _Pigment;
            float4 _MainTex_ST;
            struct Varyings
            {
                float4 pos : SV_POSITION;
                float2 uv : TEXCOORD0;
                float3 normal : TEXCOORD1;
                float3 world : TEXCOORD2;
            };
            Varyings vert(appdata_base v)
            {
                Varyings o;
                o.pos = UnityObjectToClipPos(v.vertex);
                o.uv = TRANSFORM_TEX(v.texcoord, _MainTex);
                o.normal = mul((float3x3)UNITY_MATRIX_V, UnityObjectToWorldNormal(v.normal));
                o.world = mul(unity_ObjectToWorld,v.vertex).xyz;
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
                if (_Finish > .5) { paint = _Pigment.rgb; skin = 0; }
                paint *= lerp(float3(1,1,1), _SkinTint.rgb, skin);
                float value = dot(paint,float3(.299,.587,.114));
                paint = lerp(value.xxx, paint, lerp(1.04,.78,skin));
                // Camera-space studio lighting keeps portraits consistent across preview stages.
                float3 light = normalize(float3(.55,.72,.61));
                float key = dot(n,light);
                float face = _Face * skin;
                key = lerp(key, .42*n.x + .32*n.y + .45*n.z + .12, face);
                float lit = smoothstep(.08,.23,key);
                float3 shadow = lerp(float3(.49,.52,.71),float3(.74,.59,.71),skin);
                float3 tone = lerp(shadow,float3(.89,.83,.91),smoothstep(-.42,-.18,key));
                tone = lerp(tone,float3(1.04,1.02,1),lit);
                float3 color = paint * tone;
                color += float3(.035,.046,.085) * (1-lit) * saturate(.6-n.x);
                color += float3(.085,.025,.018) * skin * (1-abs(2*lit-1));
                float gloss = saturate(dot(n,normalize(light+float3(0,0,1))));
                float sheen = lerp(.035 * pow(gloss,8),.075 * smoothstep(.92,.99,gloss),skin);
                sheen *= 1-.85*face;
                if (_Finish > 2.5)
                {
                    float reflection = reflect(float3(0,0,-1),n).y;
                    color *= lerp(.65,1.18,smoothstep(-.12,.04,reflection));
                    sheen = .46*pow(gloss,40) + .2*(1-smoothstep(.02,.14,abs(reflection-.35)));
                }
                else if (_Finish > 1.5)
                {
                    float band = abs(n.y-.34+.085*sin(i.uv.x*65));
                    sheen = (.065*pow(gloss,5)+.17*(1-smoothstep(.04,.18,band)))*saturate(n.z+.15);
                }
                float rim = smoothstep(.48,.89,1-saturate(n.z)) * saturate(.82*n.x+.76*n.y);
                color *= _ArmorLight.rgb;
                color += float3(1,.89,.73) * _ArmorLight.rgb * (sheen + .37*rim);
                color += float3(.024,.017,.031);
                if (_StageSun.w > .5)
                {
                    float beam = smoothstep(.05,.9,(_StageSun.x+.25)*n.x+.76*n.y-.22*n.z);
                    float3 ambient = lerp(float3(.71,.65,.60),float3(.96,.84,.68),lit);
                    color = lerp(color,value.xxx,.12)*ambient + float3(.045,.034,.03);
                    color += float3(.36,.235,.095)*(beam+.45*rim)*_StageSun.z;
                    float3 worldNormal = mul((float3x3)UNITY_MATRIX_I_V,n);
                    float direct = sunlight(i.world)*saturate(dot(worldNormal,_StageDirection));
                    color = color*float3(.76,.79,.9)+float3(.58,.39,.19)*direct;
                    color *= lerp(float3(1,1,1),float3(.69,.73,.93),_StageDusk);
                    float3 fire = _StageFire-i.world;
                    color += float3(1,.49,.16)*exp(-2.2*length(fire))*saturate(dot(worldNormal,normalize(fire)));
                    float edge = smoothstep(.45,.91,1-saturate(n.z));
                    float3 daylightBounce = lerp(float3(.35,.64,.91),float3(.35,.68,.61),_StageFerry);
                    float3 bounce = lerp(daylightBounce,float3(.48,.57,1),_StageDusk);
                    color += bounce * edge * saturate(.28-.67*n.x+.46*n.y) * .48;
                    color += float3(1,.79,.48)*smoothstep(.72,.85,gloss)*.095*(1-skin);
                    color = lerp(dot(color,float3(.299,.587,.114)).xxx,color,1.09);
                }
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
