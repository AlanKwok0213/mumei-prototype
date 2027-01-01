Shader "Mumei/PrisonDawn"
{
    Properties { _MainTex ("Painting", 2D) = "white" {} }
    SubShader
    {
        Tags { "Queue"="Geometry-10" }
        Pass
        {
            Cull Off
            CGPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "UnityCG.cginc"
            sampler2D _MainTex;
            float _Rear, _Indoor, _Terrace;
            float4 _StageSun;
            struct Output { float4 pos : SV_POSITION; float2 uv : TEXCOORD0; float3 room : TEXCOORD1; float prop : TEXCOORD2; };
            Output vert(appdata_base v)
            {
                Output o;
                float3 p = UnityObjectToViewPos(v.vertex);
                p.y -= .25*(p.z+3);
                p.z = min(p.z,-.12);
                o.pos = mul(UNITY_MATRIX_P,float4(p,1));
                o.room = v.vertex.xyz;
                o.prop = v.texcoord.x;
                o.uv = float2(v.vertex.x/640+.5,(v.vertex.y+.25*v.vertex.z-80)/360);
                return o;
            }
            fixed4 frag(Output i) : SV_Target
            {
                float3 paint = tex2D(_MainTex,i.uv).rgb;
                float depth = _Rear-i.room.z;
                float x = i.room.x+77+depth*_StageSun.x*.74;
                float window = 1-smoothstep(65,116,abs(x));
                float bars = smoothstep(.03,.19,abs(frac(x/26+.5)-.5));
                float light = window * bars * smoothstep(0,90,depth) * (1-smoothstep(240,460,depth));
                float3 normal = abs(normalize(cross(ddx(i.room),ddy(i.room))));
                if (_Terrace > .5 && normal.y > .99 && i.prop < .5)
                {
                    float row = floor(depth/61);
                    float2 slab = float2((i.room.x+row*49)/93,depth/61);
                    float2 edges = min(frac(slab),1-frac(slab));
                    float seam = smoothstep(.004,.032,min(edges.x,edges.y));
                    float variation = frac(sin(dot(floor(slab),float2(71.2,39.1)))*4385);
                    float3 stone = float3(.47,.40,.32)*(.82+.26*variation);
                    float3 brush = tex2D(_MainTex,float2(i.uv.x,.04+.11*frac(depth/330))).rgb;
                    paint = lerp(stone,brush,.38)*(.54+.46*seam)*(.76+.24*smoothstep(0,66,depth));
                }
                float prop = i.prop;
                float grain = sin(i.room.x*3.1+sin(i.room.y*.17))*.045;
                float3 timber = lerp(paint,float3(.28,.16,.086),.67)+grain;
                paint = lerp(paint,lerp(timber,paint*.75,_Indoor),prop);
                paint *= 1-.17*normal.x*max(_Indoor,prop)+.16*normal.y*prop;
                float along = depth-40;
                float post = i.room.x+320+along*_StageSun.x;
                float d = min(abs(post-41),min(abs(post-95),min(abs(post-551),abs(post-605))));
                float cast = (1-smoothstep(4,9,d))*smoothstep(-6,0,along)*(1-smoothstep(45,59,along));
                paint *= 1-.34*cast*(1-_Indoor)*normal.y;
                float pool = exp(-.00008*pow(abs(depth-190),2));
                paint += float3(.095,.056,.02)*lerp(pool,light,_Indoor)*_StageSun.z;
                return float4(paint,1);
            }
            ENDCG
        }
    }
}
