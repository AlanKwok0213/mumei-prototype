using System.Collections.Generic;
using UnityEngine;

namespace Mumei
{
    internal enum StageKind
    {
        Cell, Market, Camp, Treasure, Ruins, Ferry, Plains, Chapel, Marsh, WarCamp,
        Keep, Dock, Street, Sewer, Ramparts, Court, Canyon, Bridge, Arena, Throne
    }

    // Dimensions are in protagonist heights. The actor's soles mark the origin.
    sealed partial class Diorama
    {
        readonly List<Vector3> points = new();
        readonly List<Color32> colors = new();
        readonly List<Vector2> edges = new();
        readonly List<int> triangles = new();
        readonly System.Random random = new(173);
        readonly GameObject room;
        readonly Mesh mesh;
        readonly Material material;
        readonly Camera sun;
        readonly RenderTexture depth;
        readonly Shader caster;
        readonly Camera eye;
        readonly Vector2 offset;
        readonly float units;
        readonly Vector3 aim = new(0,0,3);
        readonly Vector3 light = new Vector3(.57f,.85f,1).normalized;
        static readonly Color Rock = new(.42f,.405f,.405f);
        static readonly Color Ash = new(.27f,.275f,.32f);
        static readonly Color Oak = new(.43f,.245f,.13f);
        static readonly Color Iron = new(.16f,.165f,.18f);
        static readonly Color Brass = new(.82f,.53f,.22f);

        float Range(float low,float high) => Mathf.Lerp(low,high,(float)random.NextDouble());

        public Diorama(Transform root,Camera camera,Vector2 centre,float worldPerPixel,StageKind kind)
        {
            eye = camera;
            offset = centre;
            units = worldPerPixel;
            room = new GameObject(kind.ToString(),typeof(MeshRenderer),typeof(MeshFilter));
            room.layer = 31;
            room.transform.SetParent(root,false);
            room.transform.localPosition = aim - Vector3.up*.5f;
            bool indoor = kind == StageKind.Cell;
            bool dusk = kind == StageKind.Camp || kind == StageKind.WarCamp || kind == StageKind.Court ||
                kind == StageKind.Throne || kind == StageKind.Sewer || kind == StageKind.Treasure;
            if (indoor) Cell();
            else
            {
                light = new Vector3(.62f,1,-.36f).normalized;
                Landscape(kind);
            }
            mesh = new Mesh { name = "Cut stone and timber", indexFormat = UnityEngine.Rendering.IndexFormat.UInt32 };
            mesh.SetVertices(points);
            mesh.SetColors(colors);
            mesh.SetUVs(0,edges);
            mesh.SetTriangles(triangles,0);
            mesh.RecalculateNormals();
            room.GetComponent<MeshFilter>().sharedMesh = mesh;
            material = new Material(Resources.Load<Shader>("Models/Stonework"));
            material.SetFloat("_Vault",indoor ? 1 : 0);
            material.SetFloat("_Dusk",dusk ? 1 : 0);
            material.SetFloat("_FerryLight",kind == StageKind.Ferry ? 1 : 0);
            material.SetFloat("_Molten",kind == StageKind.Court ? 1 : 0);
            material.SetVector("_Brazier",fire);
            room.GetComponent<MeshRenderer>().sharedMaterial = material;
            eye.backgroundColor = indoor ? new Color(1,.89f,.65f) :
                dusk ? new Color(.27f,.28f,.43f) : new Color(.69f,.84f,.95f);
            SetView(0);

            sun = new GameObject("Morning shadow camera",typeof(Camera)).GetComponent<Camera>();
            sun.transform.SetParent(root,false);
            sun.transform.localPosition = aim+light*6;
            sun.transform.localRotation = Quaternion.LookRotation(-light);
            sun.enabled = false;
            sun.cullingMask = eye.cullingMask;
            sun.orthographic = true;
            sun.orthographicSize = 3.1f;
            sun.nearClipPlane = 3;
            sun.farClipPlane = 11;
            sun.clearFlags = CameraClearFlags.SolidColor;
            sun.backgroundColor = Color.white;
            depth = new RenderTexture(1536,1536,24,RenderTextureFormat.RFloat)
                { name = "Diorama shadow map",filterMode = FilterMode.Point,wrapMode = TextureWrapMode.Clamp };
            sun.targetTexture = depth;
            sun.aspect = 1;
            caster = Resources.Load<Shader>("Models/StageDepth");
            points.Clear();
            edges.Clear();
            triangles.Clear();
            colors.Clear();
            points.TrimExcess();
            edges.TrimExcess();
            triangles.TrimExcess();
            colors.TrimExcess();
        }

        public void SetView(float yaw, float track = 0, float focus = 0, float lead = 0)
        {
            const float distance = 3.4f, near = .045f;
            var rotation = Quaternion.Euler(10,yaw,0);
            eye.transform.localPosition = aim + Vector3.right*track - rotation*Vector3.forward*distance;
            eye.transform.localRotation = rotation;
            eye.orthographic = false;
            eye.nearClipPlane = near;
            eye.farClipPlane = 40;
            float s = near*units/distance/(1+.48f*focus);
            var frame = Vector2.Lerp(offset,new Vector2(lead,0),focus);
            eye.projectionMatrix = Matrix4x4.Frustum((-640-frame.x)*s,(640-frame.x)*s,
                (-360-frame.y)*s,(360-frame.y)*s,near,40);
        }

        public void RenderShadows()
        {
            sun.RenderWithShader(caster,"");
            Shader.SetGlobalTexture("_StageDepth",depth);
            Shader.SetGlobalMatrix("_StageView",sun.worldToCameraMatrix);
            Shader.SetGlobalVector("_StageDirection",light);
            Shader.SetGlobalVector("_StageFire",room.transform.TransformPoint(fire));
            Shader.SetGlobalFloat("_StageDusk",material.GetFloat("_Dusk"));
            Shader.SetGlobalFloat("_StageFerry",material.GetFloat("_FerryLight"));
        }

        public void Dispose()
        {
            if (sun) sun.targetTexture = null;
            Object.Destroy(depth);
            Object.Destroy(mesh);
            Object.Destroy(material);
        }

        void Quad(Vector3 a,Vector3 b,Vector3 c,Vector3 d,Color tint)
        {
            int i = points.Count;
            points.Add(a); points.Add(b); points.Add(c); points.Add(d);
            edges.Add(Vector2.zero); edges.Add(Vector2.up); edges.Add(Vector2.one); edges.Add(Vector2.right);
            for (int j=0;j<4;j++) colors.Add(tint);
            triangles.Add(i); triangles.Add(i+1); triangles.Add(i+2);
            triangles.Add(i); triangles.Add(i+2); triangles.Add(i+3);
        }

        void Box(float x,float y,float z,float w,float h,float d,Color tint,float tilt=0,float yaw=0)
        {
            var q = Quaternion.Euler(0,yaw,tilt);
            Vector3 r = q*Vector3.right*(w*.5f), u = q*Vector3.up*(h*.5f), f = q*Vector3.forward*(d*.5f);
            var p = new Vector3(x,y,z);
            Quad(p-r-u-f,p-r+u-f,p+r+u-f,p+r-u-f,tint);
            Quad(p-r-u+f,p+r-u+f,p+r+u+f,p-r+u+f,tint);
            Quad(p-r+u-f,p-r+u+f,p+r+u+f,p+r+u-f,tint);
            Quad(p-r-u-f,p+r-u-f,p+r-u+f,p-r-u+f,tint);
            Quad(p-r-u-f,p-r-u+f,p-r+u+f,p-r+u-f,tint);
            Quad(p+r-u-f,p+r+u-f,p+r+u+f,p+r-u+f,tint);
        }

        void Arch(float x,float y,float z,float radius,float thickness,float depth,Color tint)
        {
            const int n = 15;
            for (int k=0;k<n;k++)
            {
                float a=k*Mathf.PI/n+.004f, b=(k+1)*Mathf.PI/n-.004f;
                Vector3 P(float angle,float r) => new(x+Mathf.Cos(angle)*r,y+Mathf.Sin(angle)*r,z);
                float outer = radius+thickness*(k==7 ? 1.24f : 1);
                var l=P(a,radius); var r=P(b,radius); var s=P(b,outer); var t=P(a,outer);
                var f=Vector3.forward*depth;
                var color=tint*Range(.82f,1.15f);
                Quad(l,r,s,t,color); Quad(l+f,t+f,s+f,r+f,color);
                Quad(l,l+f,r+f,r,color); Quad(t,s,s+f,t+f,color);
                Quad(l,t,t+f,l+f,color); Quad(r,r+f,s+f,s,color);
            }
        }

        void Crate(float x,float y,float z,float size)
        {
            for (int i=0;i<6;i++)
                Box(x+(i-2.5f)*size/6,y+size*.5f,z,size*.16f,size,size,Oak*Range(.74f,1.2f));
            foreach (int side in new[] {-1,1})
            {
                Box(x,y+size*(.5f+side*.43f),z,size*1.06f,size*.12f,size*1.07f,Oak*1.25f);
                Box(x+side*.43f*size,y+size*.5f,z,size*.1f,size,size*1.09f,Oak*.78f);
            }
            Box(x,y+size*.5f,z-size*.55f,size*1.15f,size*.1f,.018f,Oak*1.2f,45);
        }

        void Ring(Vector3 centre,float radius,float gauge,float yaw)
        {
            var rotation=Quaternion.Euler(0,yaw,0);
            for(int i=0;i<12;i++)
            {
                float angle=i*30*Mathf.Deg2Rad;
                Vector3 p=centre+rotation*new Vector3(Mathf.Cos(angle),Mathf.Sin(angle),0)*radius;
                Box(p.x,p.y,p.z,gauge,radius*.57f,gauge,Iron*1.28f,i*30,yaw);
            }
        }

        void Cell()
        {
            Box(.65f,.295f,1.133f,4,.61f,.16f,Ash*.56f);
            Box(.65f,1.64f,1.133f,4,.88f,.16f,Ash*.56f);
            for(int i=0;i<30;i++)
            {
                float x=(i+.5f)*.01f;
                float rise=Mathf.Sqrt(.09f-x*x);
                foreach(int side in new[]{-1,1})
                    Box(.57f+side*x,1.06f+rise*.5f,1.115f,.0102f,.30f-rise,.20f,Ash);
            }
            foreach (int sign in new[] {-1,1})
                Box(.57f+sign*1.3f,.91f,1.133f,2,.63f,.16f,Ash*.56f);
            Box(.65f,-.11f,0,5,.19f,5,Ash*.38f);
            for (int row=-7;row<4;row++)
            for (int col=-5;col<9;col++)
                Box(col*.4f+(row%2)*.2f,-.052f,row*.32f,.396f,.103f,.315f,Rock*Range(.78f,1.12f));
            const float window=.57f;
            for (int row=0;row<17;row++)
            {
                float y=(row+.5f)*.12f;
                for (int side=-1;side<=1;side+=2)
                {
                    float start=row>=5 && row<10 ? .30f : 0;
                    for (int i=0;i<11;i++)
                    {
                        float width=i==0 && row%2==1 ? .15f : .3f;
                        Box(window+side*(start+width*.5f),y,1.12f+Range(-.009f,.009f),
                            width-.003f,.117f,.21f,Rock*Range(.64f,1.12f));
                        start+=width;
                    }
                    for (int i=-8;i<4;i++)
                        Box(side<0 ? -1.04f : 2.58f,y,i*.32f+(row%2)*.16f,.24f,.117f,.316f,Rock*Range(.62f,1));
                }
            }
            Box(.65f,2.06f,0,4,.12f,4,Ash);
            Arch(window,.91f,.957f,.30f,.092f,.27f,Rock*1.3f);
            for (int i=-2;i<=2;i++)
            {
                float h=.31f+Mathf.Sqrt(.09f-i*i*.0121f);
                Box(window+i*.11f,.60f+h*.5f,1.06f,.024f,h,.034f,Iron);
            }
            Box(window,.868f,1.055f,.62f,.025f,.04f,Iron);
            Box(window,.576f,1.04f,.83f,.064f,.36f,Rock*1.38f);
            foreach (int side in new[] {-1,1})
            {
                for (int i=0;i<3;i++)
                    Box(window+side*.344f,.66f+i*.1f,1.065f,.09f,.098f,.24f,Rock*1.25f);
                float x=window+side*1.19f;
                for (int i=0;i<11;i++)
                    Box(x,.083f+i*.166f,.91f,.213f,.163f,.32f,Rock*Range(.82f,1.24f));
                Box(x,.09f,.89f,.32f,.18f,.43f,Ash);
                Box(x,.20f,.89f,.29f,.05f,.4f,Rock);
                Box(x,1.21f,.89f,.31f,.08f,.4f,Rock);
            }
            Arch(window,1.25f,.77f,1.08f,.16f,.28f,Rock);
            const float door=1.34f;
            for (int i=-4;i<=4;i++)
            {
                float h=.78f+Mathf.Sqrt(.09f-i*i*.004225f);
                Box(door+i*.065f,h*.5f,.966f,.062f,h,.087f,Oak*Range(.55f,.96f));
            }
            Arch(door,.78f,.867f,.30f,.08f,.14f,Rock);
            foreach(int side in new[]{-1,1})
                for(int i=0;i<6;i++)
                    Box(door+side*.34f,.065f+i*.13f,.932f,.084f,.126f,.135f,Rock*Range(.86f,1.14f));
            Box(door-.157f,.43f,.875f,.08f,.16f,.036f,Iron);
            Ring(new Vector3(door-.157f,.423f,.842f),.039f,.011f,0);
            Box(-.62f,.99f,.735f,.12f,.14f,.04f,Iron);
            for(int i=0;i<15;i++)
                Ring(new Vector3(-.62f+.037f*Mathf.Sin(i*.27f),.97f-i*.041f,.68f),.028f,.009f,i%2==0 ? 8 : 67);
            Ring(new Vector3(-.655f,.314f,.68f),.075f,.016f,0);
            foreach (float y in new[]{.16f,.48f,.77f})
            {
                Box(door,y,.91f,.59f,.045f,.03f,Iron);
                for (int i=-2;i<=2;i++) Box(door+i*.12f,y,.889f,.014f,.014f,.014f,Brass);
            }
            Crate(-.57f,0,.38f,.36f);
            Crate(-.63f,.36f,.42f,.21f);
            Crate(1.87f,0,.22f,.46f);
            Box(.63f,.145f,.70f,.72f,.05f,.32f,Oak);
            for (int i=0;i<12;i++) Box(.31f+.057f*i,.19f,.70f,.056f,Range(.04f,.068f),.32f,Brass*.71f);
            foreach(float x in new[]{.32f,.95f}) Box(x,.065f,.7f,.046f,.13f,.3f,Oak);
            for (int i=-7;i<=7;i++)
            {
                float h=Range(.66f,1.36f), z=Range(5.8f,8.6f);
                Box(i*.46f,h*.5f,z,.44f,h,.54f,Ash);
                Box(i*.46f,h,z,.53f,.1f,.6f,Rock);
                Spire(i*.46f,h,z,.39f,.16f,.43f,Oak,5);
            }
        }
    }
}
