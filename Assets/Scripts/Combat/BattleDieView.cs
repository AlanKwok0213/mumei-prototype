using UnityEngine;
using UnityEngine.UI;

namespace Mumei
{
    public sealed class BattleDieView : MonoBehaviour
    {
        Camera eye;
        Transform cube;
        RenderTexture target;
        Material shell;
        Material enamel;
        readonly SpriteRenderer[] sides = new SpriteRenderer[6];

        public void Build(DiceRoller dice, int index, DieFace result, Sprite[] art, EquipmentItem source = null)
        {
            Color tint = source == null ? new Color(.83f,.12f,.09f) :
                source.IsWeapon ? new Color(.61f,.29f,.87f) :
                source.IsBoots || source.Id == "medic" ? new Color(.06f,.68f,.45f) : new Color(.09f,.42f,.85f);
            enamel = new Material(Resources.Load<Shader>("Shaders/DiceEnamel"));
            enamel.SetColor("_Enamel",tint);
            var display = new GameObject("Model",typeof(RawImage)).GetComponent<RawImage>();
            display.transform.SetParent(transform,false);
            display.rectTransform.sizeDelta = Vector2.one*158;
            display.raycastTarget = false;
            target = new RenderTexture(256,256,24);
            display.texture = target;
            eye = new GameObject("DieCamera",typeof(Camera)).GetComponent<Camera>();
            eye.enabled = false;
            eye.orthographic = true;
            eye.orthographicSize = .92f;
            eye.clearFlags = CameraClearFlags.SolidColor;
            eye.backgroundColor = Color.clear;
            eye.cullingMask = 1<<30;
            eye.farClipPlane = 6;
            eye.targetTexture = target;
            eye.transform.position = new Vector3(0,-500,0);
            cube = new GameObject("DieMesh",typeof(MeshFilter),typeof(MeshRenderer)).transform;
            cube.GetComponent<MeshFilter>().sharedMesh = Resources.GetBuiltinResource<Mesh>("Cube.fbx");
            cube.SetParent(eye.transform,false);
            cube.localPosition = Vector3.forward*3;
            cube.gameObject.layer = 30;
            shell = new Material(Shader.Find("Sprites/Default")) { color = Color.Lerp(Color.black,tint,.45f) };
            cube.GetComponent<MeshRenderer>().sharedMaterial = shell;
            int first = 0;
            while (first < 5 && dice.Side(index,first) != result) first++;
            for (int j=0;j<6;j++)
            {
                var face = sides[j] = new GameObject("Rune",typeof(SpriteRenderer)).GetComponent<SpriteRenderer>();
                face.gameObject.layer = 30;
                face.transform.SetParent(cube,false);
                face.sprite = art[(int)dice.Side(index,(first+j)%6)];
                face.sharedMaterial = enamel;
                face.transform.localScale = Vector3.one*(.98f/face.sprite.bounds.size.x);
                var turn = j<4 ? Quaternion.Euler(0,j*90,0) : Quaternion.Euler(j==4 ? 90 : -90,0,0);
                face.transform.localRotation = turn;
                face.transform.localPosition = turn*Vector3.back*.504f;
                face.sortingOrder = 1;
            }
        }

        public void Pose(Quaternion rotation)
        {
            cube.localRotation = rotation;
            foreach (var face in sides)
            {
                float front = face.transform.forward.z;
                face.enabled = front>0;
                float light = .48f+.52f*Mathf.Max(0,front);
                face.color = new Color(light,light,light);
            }
            cube.gameObject.SetActive(true);
            eye.Render();
            cube.gameObject.SetActive(false);
        }

        void OnDestroy()
        {
            if (eye) Destroy(eye.gameObject);
            if (target) Destroy(target);
            if (shell) Destroy(shell);
            if (enamel) Destroy(enamel);
        }
    }
}
