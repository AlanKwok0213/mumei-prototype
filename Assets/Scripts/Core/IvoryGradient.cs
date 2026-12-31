using UnityEngine;
using UnityEngine.UI;

public sealed class IvoryGradient : BaseMeshEffect
{
    public override void ModifyMesh(VertexHelper mesh)
    {
        if (!IsActive()) return;
        var vertex = new UIVertex();
        for (int i = 0; i < mesh.currentVertCount; i++)
        {
            mesh.PopulateUIVertex(ref vertex, i);
            // Unity Text emits each glyph clockwise from the top left.
            Color color = vertex.color;
            if (color.grayscale <= .65f) continue;
            var tint = i % 4 < 2 ? Color.white : new Color(1f, .91f, .76f);
            tint.a = color.a;
            vertex.color = Color.Lerp(color, tint, .7f);
            mesh.SetUIVertex(vertex, i);
        }
    }
}
