using UnityEngine;
using UnityEngine.UI;

namespace Mumei
{
    // One transparent UI mesh per exchange, independent of combat RNG and camera zoom.
    public sealed class CombatFlare : MaskableGraphic
    {
        string action;
        float age;
        int bossAct;
        public int BossAct => bossAct;

        public static CombatFlare Spawn(Transform parent, Vector2 point, bool right, string label, int bossAct = 0)
        {
            var go = new GameObject("Impact_" + label, typeof(RectTransform), typeof(CanvasRenderer));
            go.transform.SetParent(parent, false);
            var fx = go.AddComponent<CombatFlare>();
            fx.raycastTarget = false;
            fx.action = label;
            fx.bossAct = bossAct;
            fx.rectTransform.sizeDelta = Vector2.one * 480;
            fx.rectTransform.anchoredPosition = point;
            fx.rectTransform.localScale = new Vector3(right ? 1 : -1, 1, 1);
            return fx;
        }

        public void Advance(float progress)
        {
            age = Mathf.Clamp01(progress);
            SetVerticesDirty();
        }

        protected override void OnPopulateMesh(VertexHelper vh)
        {
            vh.Clear();
            bool guard = action == "格擋" || action == "舉盾" || action == "盾反";
            bool evade = action == "側步" || action == "未命中";
            bool cut = action == "居合斬";
            bool heavy = action == "重擊" || action == "盾反";
            Color tint = !evade && bossAct == 2 ? new Color(.18f,.91f,1) :
                !evade && bossAct == 3 ? new Color(1,.24f,.045f) :
                guard ? new Color(.19f,.72f,1) : evade ? new Color(.34f,1,.76f) :
                cut ? new Color(.72f,.45f,1) : heavy ? new Color(1,.25f,.08f) : new Color(1,.68f,.2f);
            float fade = 1 - age * age;
            float travel = 1 - Mathf.Pow(1-age,3);
            Vector2 Direction(float a) => new Vector2(Mathf.Cos(a),Mathf.Sin(a));
            void Quad(Vector2 a, Vector2 b, Vector2 c, Vector2 d, Color paint, float alpha)
            {
                int n = vh.currentVertCount;
                paint.a = alpha * fade;
                vh.AddVert(a,paint,Vector2.zero);
                vh.AddVert(b,paint,Vector2.zero);
                vh.AddVert(c,paint,Vector2.zero);
                vh.AddVert(d,paint,Vector2.zero);
                vh.AddTriangle(n,n+1,n+2);
                vh.AddTriangle(n,n+2,n+3);
            }
            void Ribbon(Vector2 a, Vector2 b, float w, float end, Color paint, float opacity)
            {
                Vector2 normal = Vector2.Perpendicular(b-a).normalized;
                Quad(a-normal*w,a+normal*w,b+normal*end,b-normal*end,paint,opacity);
            }
            if (evade)
            {
                for (int j=-1; j<=1; j++)
                {
                    var p = new Vector2(105*travel + j*20,j*36);
                    Ribbon(p-Vector2.right*136,p,0,4,tint,.85f);
                    Ribbon(p,p+Vector2.right*34,4,0,Color.white,.85f);
                }
                return;
            }
            if (bossAct == 2)
            {
                for (int ring=0;ring<2;ring++)
                {
                    float radius = 28 + travel*80 - ring*19;
                    for (int j=0;j<48;j++)
                    {
                        var a = Direction(j*Mathf.PI/24)*radius;
                        var b = Direction((j+1)*Mathf.PI/24)*radius;
                        Ribbon(a,b,4,4,tint,.32f);
                        Ribbon(a,b,1,1,Color.white,.88f);
                    }
                }
            }
            else if (bossAct == 3)
            {
                for (int j=0;j<12;j++)
                {
                    var d = Direction(j*Mathf.PI/6 + age*.35f);
                    var root = d*(21+travel*29);
                    var tip = root + d*((j%2==0 ? 99 : 58)*travel) + Vector2.up*(age*38);
                    Ribbon(root,tip,9,0,tint,.84f);
                    Ribbon(root,tip,4,0,new Color(1,.8f,.22f),1);
                }
            }
            if (guard)
            {
                float radius = 39 + travel*44;
                for (int j=0;j<6;j++)
                {
                    var a = Direction(j*Mathf.PI/3)*radius;
                    var b = Direction((j+1)*Mathf.PI/3)*radius;
                    a.x *= .68f;
                    b.x *= .68f;
                    Quad(Vector2.zero,a,b,Vector2.zero,tint,.19f);
                    Ribbon(a,b,6,6,tint,.42f);
                    Ribbon(a,b,1.6f,1.6f,Color.white,.96f);
                }
            }
            if (!guard || heavy)
            {
                Vector2 Arc(float t) => new Vector2((t-.5f)*(cut ? 418 : 264),
                    (t-.5f)*(cut ? 68 : -168) + 40*t*(1-t) + (travel-.5f)*24);
                for (int i=0;i<32;i++)
                {
                    float a = i/32f, b = (i+1)/32f;
                    float w = Mathf.Sin(a*Mathf.PI), v = Mathf.Sin(b*Mathf.PI);
                    var p = Arc(a);
                    var q = Arc(b);
                    Ribbon(p,q,w*22,v*22,tint,.17f);
                    Ribbon(p,q,w*9,v*9,tint,.79f);
                    Ribbon(p,q,w*3,v*3,Color.white,1);
                    if (cut) Ribbon(p-Vector2.up*17,q-Vector2.up*17,w*2,v*2,tint,.9f);
                }
            }
            if (cut)
            {
                for (int i=0;i<14;i++)
                {
                    float along = (i-6.5f)*22;
                    float lift = (i%2 == 0 ? 1 : -1)*(12+i%4*7)*travel;
                    var head = new Vector2(along*(.55f+.45f*travel),along*.16f+lift);
                    var tail = head-new Vector2(18+i%3*9,5)*(1-.65f*age);
                    Ribbon(tail,head,0,2,tint,.8f);
                    Ribbon(tail,head,0,.7f,Color.white,.9f);
                }
            }
            for (int i=0;i<(cut ? 9 : heavy ? 23 : 13);i++)
            {
                Vector2 d = Direction(i*2.4f);
                var tip = d*((45+i*37%97)*travel+12);
                var tail = tip-d*(10+39*(1-age));
                Ribbon(tail,tip,3,0,tint,.91f);
                Ribbon(tail,tip,1.3f,0,Color.white,1);
            }
        }
    }
}
