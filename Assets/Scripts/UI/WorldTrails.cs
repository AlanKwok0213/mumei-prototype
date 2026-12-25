using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

namespace Mumei
{
    public class WorldTrails : MaskableGraphic
    {
        readonly List<(Vector2 start, Vector2 end)> routes = new List<(Vector2, Vector2)>();

        public void AddRoute(Vector2 start, Vector2 end)
        {
            routes.Add((start,end));
            SetVerticesDirty();
        }

        protected override void OnPopulateMesh(VertexHelper mesh)
        {
            mesh.Clear();
            foreach (var (start,end) in routes)
            {
                float length = Vector2.Distance(start,end);
                const float radius = 1.5f;
                Color32 ink = new Color32(247,235,207,145);
                for (float distance=20;distance<length-18;distance+=14)
                {
                    Vector2 p = Vector2.Lerp(start,end,distance/length);
                    int first = mesh.currentVertCount;
                    mesh.AddVert(p+new Vector2(-radius,-radius),ink,Vector2.zero);
                    mesh.AddVert(p+new Vector2(-radius,radius),ink,Vector2.zero);
                    mesh.AddVert(p+new Vector2(radius,radius),ink,Vector2.zero);
                    mesh.AddVert(p+new Vector2(radius,-radius),ink,Vector2.zero);
                    mesh.AddTriangle(first,first+1,first+2);
                    mesh.AddTriangle(first,first+2,first+3);
                }
            }
        }
    }
}
