sampler2D _StageDepth;
float4x4 _StageView;
float3 _StageDirection;
float3 _StageFire;
float _StageDusk;
float _StageFerry;

float sunlight(float3 world)
{
    float3 p = mul(_StageView,float4(world,1)).xyz;
    float2 uv = p.xy/6.2+.5;
    float s = 0;
    [unroll] for(int x=-1;x<=1;x++)
    [unroll] for(int y=-1;y<=1;y++)
        s += step((-p.z-.009)/12,tex2D(_StageDepth,uv+float2(x,y)/1536).r);
    return s/9;
}
