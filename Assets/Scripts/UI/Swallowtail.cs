using UnityEngine;
using UnityEngine.UI;

namespace Mumei
{
    public class Swallowtail : MaskableGraphic
    {
        protected override void OnPopulateMesh(VertexHelper mesh)
        {
            mesh.Clear();
            void Point(float x, float y) => mesh.AddVert(new Vector3(x,y), color, Vector2.zero);
            Point(-13,-21);
            Point(-13,21);
            Point(-10,21);
            Point(-10,-21);
            Point(-10,19);
            Point(20,16);
            Point(9,6);
            Point(20,-5);
            Point(-10,-2);
            mesh.AddTriangle(0,1,2);
            mesh.AddTriangle(0,2,3);
            mesh.AddTriangle(4,5,6);
            mesh.AddTriangle(4,6,8);
            mesh.AddTriangle(8,6,7);
        }
    }
}
