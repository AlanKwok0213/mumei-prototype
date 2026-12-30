using UnityEngine;
using UnityEngine.UI;

namespace Mumei
{
    /// <summary>
    /// Projects a paper-doll part onto the ground in the doll root's local space,
    /// so the cast shadow stays correct when the capture switches canvas mode.
    /// </summary>
    public class PaperDollCastShadowEffect : BaseMeshEffect
    {
        public RectTransform Space;
        public float GroundLocalY;
        public float Shear = 0.75f;
        public float Squash = 0.30f;

        public override void ModifyMesh(VertexHelper vh)
        {
            if (!IsActive() || vh == null || Space == null) return;
            var ui = new UIVertex();
            int count = vh.currentVertCount;
            for (int i = 0; i < count; i++)
            {
                vh.PopulateUIVertex(ref ui, i);
                Vector3 local = Space.InverseTransformPoint(transform.TransformPoint(ui.position));
                float h = local.y - GroundLocalY;
                local.x -= Shear * h;
                local.y = GroundLocalY + Squash * h;
                ui.position = transform.InverseTransformPoint(Space.TransformPoint(local));
                vh.SetUIVertex(ui, i);
            }
        }
    }
}
