using UnityEngine;

namespace Mumei
{
    sealed partial class Diorama
    {
        static readonly Color Pine = new(.16f,.36f,.29f);
        static readonly Color Wine = new(.59f,.105f,.105f);
        static readonly Color Linen = new(.9f,.74f,.49f);
        static readonly Color Slate = new(.19f,.28f,.37f);
        Vector3 fire = new(0,-100,0);

        void Spire(float x,float y,float z,float bottom,float top,float height,Color tint,int count=9)
        {
            var p=new Vector3(x,y,z);
            var q=p+Vector3.up*height;
            Vector3 Radial(int i)
            {
                float a=i*Mathf.PI*2/count;
                return new Vector3(Mathf.Cos(a),0,Mathf.Sin(a));
            }
            for (int i=0;i<count;i++)
            {
                Vector3 a=Radial(i), b=Radial(i+1);
                Quad(p+a*bottom,q+a*top,q+b*top,p+b*bottom,tint*Range(.88f,1.07f));
                Quad(q,q+b*top,q+a*top,q,tint);
            }
        }

        void Tree(float x,float z,float h)
        {
            float baseY = z>4 ? -.4f : 0;
            Spire(x,baseY,z,.065f*h,.027f*h,.8f*h,Oak*.64f,7);
            for (int k=0;k<5;k++)
            {
                Spire(x,baseY+h*(.21f+k*.14f),z,h*(.245f-k*.033f),.008f,h*.34f,Pine*(.74f+k*.12f),8);
                var crown = new Vector3(x,baseY+h*(.21f+k*.14f),z);
                for (int j=0;j<13;j++)
                {
                    float angle = j*2.4f + k*.61f + x;
                    var ray = new Vector3(Mathf.Cos(angle),0,Mathf.Sin(angle));
                    var side = Vector3.Cross(Vector3.up,ray)*h*.043f;
                    var tip = crown + ray*h*(.285f-k*.034f+.026f*Mathf.Sin(j*31+x));
                    var basePoint = crown + ray*h*(.17f-k*.028f);
                    Quad(tip-Vector3.up*h*.04f,basePoint-side,crown+Vector3.up*h*.19f,
                        basePoint+side,Pine*(.85f+.1f*k+.16f*Mathf.Cos(angle)));
                }
            }
        }

        void Tower(float x,float z,float h)
        {
            Spire(x,-.4f,z,.44f,.39f,h+.4f,Rock,12);
            for(int i=0;i<4;i++)
                Spire(x,h*(i+1)/4-.08f,z,.445f,.45f,.08f,Ash,12);
            for(int i=0;i<10;i++)
            {
                float a=i*Mathf.PI*.2f;
                Box(x+.39f*Mathf.Sin(a),h+.08f,z+.39f*Mathf.Cos(a),.15f,.16f,.11f,Rock,0,i*36);
                Box(x+.4f*Mathf.Sin(a),h-.32f,z+.4f*Mathf.Cos(a),.048f,.21f,.024f,Iron,0,i*36);
            }
        }

        void Street(float x,float z,Color cloth)
        {
            Box(x,.94f,z,1.65f,1.88f,1.22f,Linen*.83f);
            for (int i=-2;i<=2;i++)
                Box(x+i*.39f,.96f,z-.627f,.065f,1.92f,.08f,Oak*.63f);
            foreach (float y in new[] {.13f,.92f,1.83f}) Box(x,y,z-.64f,1.68f,.085f,.1f,Oak*.74f);
            foreach (int side in new[]{-1,1})
            {
                Box(x+.42f*side,2.12f,z,1.14f,.12f,1.55f,cloth*.7f,-side*36);
                Box(x+.4f*side,1.38f,z-.668f,.39f,.5f,.05f,Slate);
                for (int k=-1;k<=1;k++)
                    Box(x+.4f*side+k*.15f,1.38f,z-.705f,.024f,.5f,.04f,Oak);
                Box(x+.4f*side,1.38f,z-.705f,.39f,.027f,.04f,Oak);
                Box(x+.72f*side,.58f,z-1.28f,.055f,1.16f,.055f,Oak);
            }
            for (int j=0;j<9;j++)
            {
                float a=x+(j-4)*.18f;
                var dye=j%2==0 ? cloth : Linen;
                Quad(new(a-.09f,1.39f,z-.67f),new(a+.09f,1.39f,z-.67f),
                    new(a+.09f,1.15f,z-1.34f),new(a-.09f,1.15f,z-1.34f),dye);
                Box(a,1.08f,z-1.34f,.178f,.14f,.025f,dye);
                Box(a,.18f,z-1.21f,.174f,.36f,.37f,Oak*Range(.8f,1.2f));
                for (int k=0;k<3;k++)
                    Spire(a+Range(-.05f,.05f),.37f,z-1.32f+.089f*k,.063f,.033f,.085f,
                        j<3 ? Wine : j<6 ? Brass : Pine*1.6f,7);
            }
            Box(x,.366f,z-1.21f,1.68f,.055f,.44f,Oak*1.42f);
        }

        void Standard(float x,float z,Color cloth)
        {
            Spire(x,0,z,.028f,.018f,1.59f,Oak);
            Spire(x,1.59f,z,.059f,.005f,.16f,Brass);
            Box(x,1.46f,z,.55f,.035f,.034f,Brass);
            for(int i=-5;i<=5;i++)
            {
                float h=.65f+.036f*Mathf.Abs(i);
                float fold=z-.055f+.038f*Mathf.Sin(i*1.22f);
                Box(x+.04f*i,1.45f-h*.5f,fold,.041f,h,.047f,Mathf.Abs(i)==5 ? Brass : cloth);
                Box(x+.04f*i,1.1f,fold-.027f,.041f,.04f*(6-Mathf.Abs(i)),.012f,Brass);
            }
        }

        void Brazier(float x,float z)
        {
            fire=new Vector3(x,.29f,z);
            for (int j=0;j<26;j++)
            {
                var centre = new Vector3(x+.13f*Mathf.Sin(j*2.4f),.18f,z+.08f*Mathf.Cos(j*2.4f));
                var width = Vector3.right*(.003f+.001f*(j%4));
                var height = Vector3.up*.012f;
                Quad(centre-width,centre+height,centre+width,centre-height,new Color(j/26f,1,0,.04f));
            }
            for (int i=0;i<12;i++)
            {
                float a=i*Mathf.PI/6;
                Spire(x+.235f*Mathf.Cos(a),0,z+.235f*Mathf.Sin(a),.075f,.059f,Range(.065f,.125f),Rock,6);
                Box(x,.067f,z,.31f,.049f,.045f,Oak*.6f,i%2*18,i*30);
                Spire(x+Range(-.09f,.09f),.08f,z+Range(-.08f,.08f),.071f,.004f,Range(.11f,.36f),
                    new Color(1,.49f,.05f,0),6);
            }
        }

        void Tent(float x,float z,Color cloth)
        {
            foreach (int side in new[]{-1,1})
            {
                Box(x+side*.36f,.49f,z,1.28f,.046f,1.44f,cloth,-side*54);
                Box(x+side*.36f,.49f,z-.75f,1.34f,.046f,.05f,Oak,-side*54);
                Box(x+side*.36f,.49f,z-.78f,1.32f,.012f,.01f,Brass,-side*54);
                Box(x+side*.51f,.5f,z-.83f,1.43f,.009f,.009f,Linen,-side*44);
                Box(x+side*1.02f,.06f,z-.83f,.034f,.18f,.032f,Oak,side*14);
                for (int stitch=0;stitch<8;stitch++)
                    Box(x+side*(.12f+stitch*.068f),.82f-stitch*.092f,z-.79f,.045f,.015f,.015f,
                        Brass,side*36);
                Quad(new(x,.98f,z-.71f),new(x+side*.7f,0,z-.71f),
                    new(x+side*.28f,0,z-.71f),new(x,.88f,z-.71f),cloth*.88f);
            }
            Box(x,1,z,.06f,.07f,1.64f,Oak);
            Box(x,.38f,z+.66f,.46f,.76f,.05f,Iron);
        }

        void Coffer(float x,float z)
        {
            Box(x,.16f,z,.62f,.32f,.39f,Oak);
            Box(x,.33f,z,.66f,.055f,.43f,Brass);
            Box(x,.49f,z+.19f,.62f,.32f,.06f,Oak);
            for (int side=-1;side<=1;side+=2)
            {
                Box(x+side*.25f,.16f,z,.054f,.33f,.414f,Brass);
                Box(x+side*.25f,.49f,z+.19f,.054f,.34f,.086f,Brass);
            }
            Box(x,.27f,z-.215f,.092f,.11f,.025f,Brass);
            Box(x,.27f,z-.231f,.024f,.05f,.01f,Iron);
            for (int i=0;i<55;i++)
                Spire(x+Range(-.26f,.26f),Range(.35f,.39f),z+Range(-.16f,.14f),.036f,.036f,.015f,Brass*1.25f,8);
        }

        void Water(float y, float near, float far, Color tint)
        {
            tint.a = .08f;
            Quad(new(-12,y,near),new(-12,y,far),new(12,y,far),new(12,y,near),tint);
        }

        void RoseWindow(float x, float y, float z, float radius)
        {
            var centre = new Vector3(x,y,z);
            Vector3 Ray(float a) => new Vector3(Mathf.Cos(a),Mathf.Sin(a),0)*radius;
            for (int j=0;j<24;j++)
            {
                float angle = j*Mathf.PI/12;
                var a = Ray(angle);
                var b = Ray(angle+Mathf.PI/12);
                var tip = Ray(angle+Mathf.PI/24);
                var glass = j%2==0 ? new Color(.18f,.66f,.97f,.12f) : new Color(.54f,.32f,.81f,.12f);
                Quad(centre,centre+a,centre+b,centre,glass);
                Quad(centre+a,centre+a*1.08f,centre+b*1.08f,centre+b,Brass);
                var front = centre+Vector3.back*.012f;
                Quad(front,front+a*.51f,front+tip*.91f,front+b*.51f,
                    j%3==0 ? new Color(1,.69f,.27f,.12f) : new Color(.19f,.85f,.89f,.12f));
                Quad(front,front+a,front+a*.93f+tip*.07f,front,Iron);
            }
        }

        void Citadel(StageKind kind)
        {
            bool throne=kind==StageKind.Throne;
            for (int i=-3;i<=4;i++)
            {
                float x=.68f+i*1.52f;
                Arch(x,1.12f,2.35f,.66f,.14f,.38f,Rock);
                for(int j=0;j<7;j++)
                    Box(x-.76f,.08f+j*.16f,2.53f,.21f,.156f,.37f,Rock*Range(.81f,1.08f));
                Box(x-.76f,1.105f,2.53f,.35f,.095f,.47f,Rock);
                if (throne || kind==StageKind.Sewer || kind==StageKind.Arena)
                    Box(x,1.45f,2.96f,1.53f,3,.16f,Ash*.57f);
                if (i%2==0) Standard(x-.76f,1.94f,throne ? Wine : Slate);
            }
            if (throne)
            {
                for(int j=0;j<4;j++) Box(.68f,j*.065f,1.72f,1.45f-j*.16f,.08f,1.42f-j*.18f,Ash);
                Box(.68f,.73f,1.96f,.61f,.99f,.15f,Wine);
                Box(.68f,.39f,1.74f,.62f,.3f,.45f,Oak);
                for(int j=-3;j<=3;j++)
                    Spire(.68f+.095f*j,.98f,1.96f,.064f,.006f,.65f-.11f*Mathf.Abs(j),Brass);
                Box(.68f,.008f,-.65f,.72f,.01f,3.32f,Wine);
                foreach(int side in new[]{-1,1}) Box(.68f+side*.34f,.016f,-.65f,.02f,.008f,3.32f,Brass);
            }
            if (throne)
            {
                foreach (float x in new[]{-.37f,1.73f})
                {
                    Spire(x,0,1.04f,.11f,.065f,.63f,Brass);
                    Spire(x,.63f,1.04f,.065f,.17f,.11f,Brass);
                    Spire(x,.74f,1.04f,.082f,.005f,.21f,new Color(1,.67f,.15f,0));
                }
                fire = new Vector3(.68f,.72f,1.51f);
            }
            if (kind==StageKind.Court)
            {
                fire = new Vector3(.68f,.25f,.91f);
                var lava = new Color(1,.34f,.05f,.16f);
                Quad(new(-6,.025f,.62f),new(-6,.025f,3.4f),new(6,.025f,3.4f),new(6,.025f,.62f),lava);
                for (int k=-2;k<=2;k++)
                {
                    float x=.68f+k*1.52f;
                    Quad(new(x-.19f,0,2.68f),new(x-.12f,1.98f,2.68f),
                        new(x+.12f,1.98f,2.68f),new(x+.19f,0,2.68f),lava);
                    for(int j=0;j<9;j++) Ring(new Vector3(x-.45f,1.36f-j*.11f,1.62f),.068f,.018f,j%2*66);
                }
                for(int j=-7;j<12;j++) Spire(j*.27f,0,.65f,.17f,.11f,.075f+.055f*Mathf.Cos(j*2.4f),Ash,6);
            }
            if (kind==StageKind.Ramparts)
            {
                Box(.7f,.17f,1.04f,6,.34f,.29f,Ash);
                for (int k=-5;k<=9;k++)
                    Box(.43f*k,.47f,1.04f,.24f,.27f,.29f,Rock);
                Standard(-.72f,.8f,Wine);
                Standard(2.18f,.8f,Wine);
            }
            if (kind==StageKind.Sewer)
            {
                for(int k=-2;k<=3;k++)
                {
                    float x=.73f+k*1.57f;
                    Arch(x,.08f,1.36f,.49f,.16f,.37f,Rock);
                    for(int j=-4;j<=4;j++)
                        Box(x+j*.099f,.26f,1.49f,.035f,.52f,.05f,Iron);
                }
                Water(.027f,.58f,2.68f,new Color(.09f,.27f,.25f));
            }
            if (kind==StageKind.Arena)
            {
                for(int j=0;j<5;j++)
                    Box(.68f,.084f+j*.17f,1.15f+j*.27f,7,.17f,.3f,j%2==0 ? Ash : Rock);
                for (int i=-1;i<=1;i++) Standard(.7f+i*1.42f,.88f,Wine);
            }
            if (kind==StageKind.Chapel)
            {
                for(int i=-1;i<=1;i++) RoseWindow(.68f+1.52f*i,1.03f,2.59f,.53f);
                Box(.71f,.20f,1.1f,.62f,.4f,.35f,Ash);
                Box(.71f,.43f,1.1f,.78f,.068f,.45f,Rock);
                for(int i=-2;i<=2;i++)
                {
                    float x=.71f+i*.12f;
                    Spire(x,.46f,1.1f,.022f,.022f,.18f,Linen);
                    Spire(x,.64f,1.1f,.025f,.001f,.078f,new Color(1,.68f,.14f,0));
                }
            }
        }

        void Landscape(StageKind kind)
        {
            bool dock=kind==StageKind.Dock || kind==StageKind.Ferry || kind==StageKind.Bridge;
            bool stone=kind==StageKind.Market || kind==StageKind.Street || kind==StageKind.Keep ||
                kind==StageKind.Throne || kind==StageKind.Ramparts || kind==StageKind.Arena ||
                kind==StageKind.Court || kind==StageKind.Sewer;
            float shore = dock ? .96f : 3.5f;
            Box(0,-.19f,shore-3.5f,14,.32f,7,dock ? Oak*.5f : stone ? Ash : new Color(.43f,.35f,.21f));
            if (dock || stone)
            {
                for(int j=-10;j<(dock ? 5 : 15);j++)
                for(int i=-5;i<9;i++)
                    Box(i*.56f+(j%2)*.28f,-.04f,j*.229f,.555f,.079f,.224f,
                        (dock ? Oak : Rock)*Range(.76f,1.22f));
            }
            else
            {
                Box(.7f,-.048f,0,12,.09f,7,kind==StageKind.Marsh ? Pine*.79f : new Color(.54f,.435f,.28f));
                for(int i=0;i<560;i++)
                {
                    float x=Range(-3,5),z=Range(-2,3.35f);
                    float size=Range(.014f,.072f);
                    if (z>.67f || z<-.69f)
                    {
                        for (int blade=-2;blade<=2;blade++)
                        {
                            var p = new Vector3(x+blade*.009f,0,z+Range(-.018f,.018f));
                            var tip = p+new Vector3(blade*.018f,size*Range(.8f,2.1f),.014f);
                            Quad(p-Vector3.right*.008f,tip,tip,p+Vector3.right*.008f,
                                Color.Lerp(Pine,Linen,Range(.08f,.52f)));
                        }
                    }
                    else Spire(x,-.004f,z,size,.64f*size,size*.22f,Rock*Range(.78f,1.3f),5);
                }
            }
            Water(dock ? -.08f : -.45f,shore,17,kind == StageKind.Ferry
                ? new Color(.093f,.39f,.34f) : new Color(.13f,.48f,.64f));
            for (int i=-10;i<=12;i++)
            {
                float h=Range(1.7f,4.5f);
                Spire(i*1.17f,-.6f,Range(8,13),2.13f,.13f,h,Slate,7);
            }
            if (kind!=StageKind.Canyon && !dock)
                for(int i=-9;i<14;i++) Tree(i*.63f,Range(4.5f,7.4f),Range(1.13f,2.65f));
            if (kind == StageKind.Ferry)
            {
                Box(0,-.22f,7.8f,24,.62f,1.7f,Pine*.65f);
                for (int i=-13;i<=13;i++)
                {
                    float x = i*.81f + .18f*Mathf.Sin(i*2.3f);
                    float z = 7.5f + .52f*Mathf.Sin(i*1.4f);
                    Tree(x,z,2.05f + .7f*Mathf.Sin(i*2.1f));
                }
            }
            switch(kind)
            {
                case StageKind.Market:
                case StageKind.Street:
                    for(int i=-1;i<4;i++) Street(-.37f+i*1.83f,2.32f+Mathf.Abs(i)*.23f,i%2==0 ? Wine : Slate);
                    Crate(-.65f,0,.43f,.36f);
                    Crate(2.29f,0,.71f,.51f);
                    break;
                case StageKind.Camp:
                case StageKind.WarCamp:
                    Tent(-.22f,1.74f,Linen);
                    Tent(1.65f,2.01f,Wine);
                    Standard(.69f,1.11f,Wine);
                    Brazier(.53f,.72f);
                    Crate(-.58f,0,.43f,.32f);
                    break;
                case StageKind.Treasure:
                    Coffer(.58f,-.04f);
                    Crate(-.48f,0,.89f,.43f);
                    Arch(.43f,.87f,1.59f,.64f,.14f,.41f,Rock);
                    foreach (float x in new[]{-.28f,1.14f}) Box(x,.44f,1.8f,.22f,.88f,.39f,Rock);
                    break;
                case StageKind.Dock:
                case StageKind.Ferry:
                case StageKind.Bridge:
                    for(int i=-4;i<8;i++)
                    {
                        Spire(i*.69f,0,.83f,.057f,.057f,.49f,Oak);
                        Box(i*.69f,.34f,.83f,.71f,.056f,.055f,Oak*1.15f);
                    }
                    Tower(kind==StageKind.Dock ? .23f : 1.22f,5,2.51f);
                    if (kind==StageKind.Bridge)
                    {
                        Tower(-.85f,4.8f,2.3f);
                        for(int k=-2;k<4;k++) Arch(.72f+k*1.71f,-.11f,2.62f,.73f,.16f,.46f,Rock);
                    }
                    else if (kind==StageKind.Dock)
                    {
                        Box(1.19f,.78f,1.22f,.11f,1.65f,.12f,Oak);
                        Box(.71f,1.18f,1.22f,1.34f,.085f,.09f,Oak,13);
                        Box(.95f,.89f,1.22f,.82f,.066f,.08f,Oak,-46);
                        for(int j=0;j<5;j++) Ring(new Vector3(.14f,1.04f-j*.082f,1.22f),.05f,.014f,j%2*61);
                        Ring(new Vector3(.14f,.55f,1.22f),.11f,.029f,0);
                        for(int i=0;i<4;i++)
                            Crate(.55f+i*.36f,0,1.01f,.35f);
                        Crate(.78f,.35f,1.01f,.32f);
                        for (int i=0;i<3;i++)
                        {
                            float x=-.68f+i*.34f;
                            Spire(x,0,.49f,.16f,.16f,.39f,Oak,12);
                            foreach(float y in new[]{.05f,.28f}) Spire(x,y,.49f,.166f,.166f,.038f,Iron,12);
                        }
                    }
                    else
                    {
                        Box(.3f,.88f,3.1f,.05f,1.91f,.05f,Oak);
                        Box(.6f,.04f,3.1f,1.82f,.23f,.5f,Oak);
                        Box(.6f,.17f,3.1f,1.92f,.044f,.55f,Oak*1.18f);
                        for (int j=0;j<10;j++)
                        {
                            Vector3 Sail(int k,float u) => new(.34f+u*(1-k*.093f),.29f+.136f*k,
                                3.1f-.18f*Mathf.Sin(k*Mathf.PI/10));
                            Quad(Sail(j,0),Sail(j+1,0),Sail(j+1,1),Sail(j,1),
                                j==2 || j==7 ? Wine*.8f : Linen*.85f);
                        }
                        Quad(new(.29f,1.79f,3.1f),new(-.19f,1.67f,3.1f),new(.29f,1.59f,3.1f),new(.29f,1.59f,3.1f),Wine);
                        Crate(-.62f,0,.48f,.41f);
                    }
                    break;
                case StageKind.Plains:
                    for(int i=-3;i<=5;i++)
                        if (i<0 || i>2) Tree(i*.84f,Range(1.68f,3),Range(1.29f,2.53f));
                    for(int j=0;j<84;j++)
                    {
                        float x=Range(-1.5f,3.1f), z=Range(.59f,1.85f), h=Range(.06f,.19f);
                        Box(x,h*.5f,z,.009f,h,.009f,Pine);
                        Box(x,h,z,.041f,.036f,.032f,j%3==0 ? Brass : Linen,37*j);
                    }
                    Box(.63f,.21f,1.03f,4,.07f,.06f,Oak);
                    for(int i=-2;i<=4;i++) Box(i*.67f,.19f,1,.064f,.38f,.064f,Oak);
                    break;
                case StageKind.Marsh:
                    Water(.024f,.48f,3.6f,new Color(.12f,.38f,.34f));
                    for(int i=-6;i<=9;i++)
                    {
                        float x=i*.37f, z=Range(.59f,2.1f);
                        Spire(x,0,z,.125f,.036f,Range(.24f,1.6f),Oak*.73f,6);
                        for(int j=0;j<6;j++)
                            Spire(x+Range(-.13f,.13f),0,z-.12f,.034f,.002f,Range(.13f,.37f),Pine*1.25f,4);
                    }
                    break;
                case StageKind.Canyon:
                    for(int i=-3;i<6;i++)
                    {
                        float z=Range(1.85f,3.4f), h=Range(.88f,2.65f);
                        for(int layer=0;layer<8;layer++)
                        {
                            float r=.61f-layer*.034f+.035f*Mathf.Sin(i+layer*2);
                            var sandstone=Color.Lerp(new Color(.61f,.24f,.14f),new Color(.97f,.68f,.39f),
                                .42f+.36f*Mathf.Cos(layer*2.4f));
                            Spire(i*.86f,h*layer/8,z,r,r-.028f,h*.13f,sandstone,8);
                        }
                    }
                    break;
                default:
                    Citadel(kind);
                    if(kind==StageKind.Keep || kind==StageKind.Ramparts) Tower(.8f,4.34f,2.83f);
                    if(kind==StageKind.Ruins || kind==StageKind.Chapel)
                        for(int i=0;i<21;i++) Box(Range(.46f,2.27f),.07f,Range(.82f,1.64f),.27f,.15f,.21f,Rock,Range(-37,37));
                    break;
            }
        }
    }
}
